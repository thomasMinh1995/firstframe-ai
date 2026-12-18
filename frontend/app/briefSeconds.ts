export const durationLabel = /^\s*(?:thời lượng mục tiêu|target duration)\s*:\s*/i;

export function briefSeconds(constraints: string[]) {
  const rows = constraints.filter(line => durationLabel.test(line));
  const ranges = rows.map(line => {
    const words: Record<string, number> = {hai:2, ba:3, bốn:4, năm:5, sáu:6, bảy:7,
      two:2, three:3, four:4, five:5, six:6, seven:7};
    const text = line.replace(durationLabel, "").trim().replace(/\.$/, "").trim()
      .replace(/\p{L}+/gu, word => String(Object.hasOwn(words, word.toLowerCase()) ? words[word.toLowerCase()] : word));
    const minute = text.match(/^(\d+)\s*(?:phút|minutes?)(?:\s+([0-5]?\d)\s*(?:giây|seconds?))?$/i);
    if (minute) return String(Number(minute[1]) * 60 + Number(minute[2] ?? 0));
    const minutes = text.match(/^(\d+)\s*(?:[-–—]|đến|tới|to)\s*(\d+)\s*(?:phút|minutes?)$/i);
    if (minutes) return Number(minutes[1]) * 60 + "-" + Number(minutes[2]) * 60;
    return text.replace(/\s*(?:giây|seconds?)$/i, "");
  });
  if (rows.some(line => !/(?:phút|minutes?|giây|seconds?)\s*\.?\s*$/i.test(line))) {
    return {value: ranges[0], code: "duration_units" as const, problem: "Ghi đơn vị giây hoặc phút trong dòng giới hạn."};
  }
  let low = 120, high = 420;
  for (const range of ranges) {
    const pair = range.match(/^\s*(\d{1,4})(?:\s*(?:[-–—]|đến|tới|to)\s*(\d{1,4}))?\s*$/i);
    if (!pair || Number(pair[1]) < 120 || Number(pair[2] ?? pair[1]) > 420 || Number(pair[1]) > Number(pair[2])) {
      return {value: ranges[0], code: "duration_range" as const, problem: "Nhập số giây hoặc khoảng tăng dần từ 120 đến 420."};
    }
    low = Math.max(low, Number(pair[1]));
    high = Math.min(high, Number(pair[2] ?? pair[1]));
  }
  if (low > high) return {value: "", code: "duration_conflict" as const, problem: "Các mục tiêu khác nhau. Nhập lại một thời lượng chung."};
  return {value: ranges.length <= 1 ? ranges[0] ?? "" : low === high ? String(low) : low + "-" + high};
}
