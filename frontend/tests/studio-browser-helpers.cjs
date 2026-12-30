const {execFileSync}=require("node:child_process");
module.exports=execFileSync(process.env.PYTHON||"python3",["-c",`
import sys
from reportlab.pdfgen.canvas import Canvas
c = Canvas(sys.stdout.buffer, pagesize=(612, 792), invariant=1)
for n in range(1, 116):
    c.setFont("Courier", 11)
    c.drawString(82, 712, f"INT. STUDIO {n} - DAY")
    for i in range(12):
        y = 688 - i * 52
        c.drawString(82, y, f"An checks sheet {n}, row {i+1}, then looks up at the clock.")
        c.drawString(243, y - 17, "LAN" if i % 2 else "AN")
        c.drawString(173, y - 31, f"Take {i+1}. Shall we try from the top?")
    c.showPage()
c.save()
`]);
