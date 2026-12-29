import segno

url = "https://github.com/JoopStark/data4good2026_p2"  # or your specific repo URL
qr = segno.make(url, error="h")  # 'h' = high error correction (good for slides/print)
qr.save("github_qr.svg", scale=10, border=2)
qr.save("github_qr.png", scale=10, border=2)
