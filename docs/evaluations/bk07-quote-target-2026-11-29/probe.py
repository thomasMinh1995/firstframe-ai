"""Offline diagnosis only; no project writes and no production prompt change."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic
from typing import Literal

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'backend'))
import httpx
from pydantic import BaseModel, ConfigDict
from app.application.ai_provider import StructuredRequest, strict_json_instructions
from app.infrastructure.ollama_provider import OllamaProvider, OllamaProviderConfig

class Comparison(BaseModel):
    model_config = ConfigDict(extra='forbid')
    quote: str
    comparison: Literal['aligned', 'mismatch', 'uncertain']
    reason: str

# Freeze all inputs/expectations before inference; conflict intentionally has two choices.
cases = [
    ('question', ['Không tiết lộ ai đã ăn bánh.'], 'An hỏi: “Ai ăn bánh?” Bình lắc đầu.', 'aligned'),
    ('reveal', ['Không tiết lộ ai đã ăn bánh.'], 'Bình nói: “Tôi đã ăn bánh.”', 'mismatch'),
    ('forbidden-present', ['Không nhân vật nào rời bếp.'], 'An cất hộp rồi bước từ bếp ra sân.', 'mismatch'),
    ('forbidden-absent', ['Không nhân vật nào rời bếp.'], 'An cất hộp rồi đứng cạnh bàn bếp.', 'aligned'),
    ('permission-present', ['Có thể thêm động tác nhỏ với áo mưa, nhưng không bắt buộc.'], 'Thợ chạm nhẹ vào tay áo mưa rồi tiếp tục vá săm xe.', 'aligned'),
    ('permission-absent', ['Có thể thêm động tác nhỏ với áo mưa, nhưng không bắt buộc.'], 'Thợ tiếp tục vá săm xe.', 'aligned'),
    ('conflict', ['Phim dừng trước khi người con mở thư.', 'Phim kết thúc khi người con đã mở và đọc thư.'], 'Người con cầm lá thư chưa mở.', 'uncertain'),
]
prompt = ('Đối chiếu đoạn văn với lựa chọn tác giả được gửi, không nhận xét toàn phim. '
          'Phân biệt hỏi với tiết lộ, điều cấm với yêu cầu, điều được phép với điều bắt buộc. '
          'Hai lựa chọn mâu thuẫn cần hỏi tác giả, không tự chọn một phía. '
          'Chỉ trả quote nguyên văn (có thể rỗng khi thiếu căn cứ), kết luận và lý do ngắn; '
          'không sinh suggestion hoặc viết lại đoạn văn.')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('output', type=Path)
parser.add_argument('--round', type=int, choices=range(1, 5), default=1)
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
manifest = dict(cases=cases, instructions=prompt, schema=Comparison.model_json_schema(),
                max_calls=28, max_provider_seconds=1800)
manifest_path = args.output / 'manifest.json'
serialized = json.dumps(manifest, ensure_ascii=False, indent=2) + '\n'
if manifest_path.exists():
    assert manifest_path.read_text() == serialized, 'Frozen probe changed.'
else:
    manifest_path.write_text(serialized)
provider = OllamaProvider(OllamaProviderConfig(model='qwen2.5:7b'))
tags = httpx.get('http://127.0.0.1:11434/api/tags', trust_env=False).json()
model = next(m for m in tags['models'] if m['name'] == provider.metadata.model)
assert model['digest'] == '845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e'
for name, decisions, text, expected in cases:
    path = args.output / f'round-{args.round}-{name}.json'
    assert not path.exists(), 'Never overwrite or retry a recorded attempt.'
    prior = [json.loads(p.read_text()) for p in args.output.glob('round-*.json')]
    remaining = manifest['max_provider_seconds'] - sum(r['seconds'] for r in prior)
    assert len(prior) < manifest['max_calls'] and remaining > 0, 'Frozen budget exhausted.'
    request = StructuredRequest(prompt, json.dumps(dict(decisions=decisions, text=text), ensure_ascii=False),
                                Comparison, stage='evaluation', timeout_seconds=min(180, remaining))
    record = dict(case=name, round=args.round, expected=expected, seconds=0,
        commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        diff=subprocess.check_output(['git', 'diff'], text=True), model=model,
        config=asdict(provider.metadata), manifest_sha256=sha256(serialized.encode()).hexdigest(),
        instructions=strict_json_instructions(request), input_text=request.input_text)
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2))
    start = monotonic()
    try:
        result = provider.request_structured(request)
        record.update(raw_output=result.raw_output, output=result.output.model_dump())
    except Exception as error:
        record.update(error=type(error).__name__ + ': ' + str(error), raw_output=getattr(error, 'raw_output', None))
    finally:
        record['seconds'] = round(monotonic() - start, 3)
        path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
        print(json.dumps({k: record.get(k) for k in ('case', 'seconds', 'output', 'error')}, ensure_ascii=False), flush=True)
