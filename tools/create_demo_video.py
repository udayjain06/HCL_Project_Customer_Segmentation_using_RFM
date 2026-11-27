"""Create a short silent project walkthrough from the audited project charts."""

from pathlib import Path

import cv2
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "media" / "customer_rfm_project_walkthrough.mp4"
WIDTH, HEIGHT, FPS = 1280, 720, 12
BG_TOP = np.array([28, 34, 43], dtype=np.float32)
BG_BOTTOM = np.array([15, 20, 28], dtype=np.float32)
WHITE = (245, 247, 250)
MUTED = (186, 197, 210)
TEAL = (116, 212, 190)
BLUE = (208, 160, 84)


def put_text(frame, text, x, y, scale=0.8, color=WHITE, thickness=1):
    cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness, cv2.LINE_AA)


def base_slide(kicker: str, title: str, subtitle: str):
    gradient = np.linspace(0, 1, HEIGHT, dtype=np.float32)[:, None, None]
    image = (BG_TOP * (1 - gradient) + BG_BOTTOM * gradient)
    frame = np.repeat(image, WIDTH, axis=1).astype(np.uint8)
    put_text(frame, kicker.upper(), 64, 66, 0.62, TEAL, 2)
    put_text(frame, title, 64, 135, 1.12, WHITE, 2)
    put_text(frame, subtitle, 64, 176, 0.58, MUTED, 1)
    cv2.line(frame, (64, 200), (1216, 200), (77, 91, 108), 1, cv2.LINE_AA)
    put_text(frame, "CUSTOMER SEGMENTATION  |  UCI ONLINE RETAIL", 64, 687, 0.43, MUTED, 1)
    return frame


def stat_card(frame, x, y, label, value, note=""):
    cv2.rectangle(frame, (x, y), (x + 250, y + 150), (44, 55, 68), -1)
    cv2.rectangle(frame, (x, y), (x + 5, y + 150), TEAL, -1)
    put_text(frame, label.upper(), x + 20, y + 35, 0.43, MUTED, 1)
    put_text(frame, value, x + 20, y + 87, 0.9, WHITE, 2)
    if note:
        put_text(frame, note, x + 20, y + 123, 0.42, MUTED, 1)


def fit_chart(frame, chart_name: str, x=520, y=232, width=650, height=390):
    path = ROOT / "charts" / chart_name
    chart = cv2.imread(str(path))
    if chart is None:
        raise FileNotFoundError(f"Required chart not found: {path}")
    scale = min(width / chart.shape[1], height / chart.shape[0])
    resized = cv2.resize(chart, (int(chart.shape[1] * scale), int(chart.shape[0] * scale)), interpolation=cv2.INTER_AREA)
    left = x + (width - resized.shape[1]) // 2
    top = y + (height - resized.shape[0]) // 2
    cv2.rectangle(frame, (x - 8, y - 8), (x + width + 8, y + height + 8), (245, 247, 250), -1)
    frame[top:top + resized.shape[0], left:left + resized.shape[1]] = resized


def make_slides():
    slides = []

    frame = base_slide("Project walkthrough", "Customer segmentation & retention", "Python RFM analysis on the UCI Online Retail dataset")
    put_text(frame, "From raw order lines to customer value and inactivity insights", 64, 285, 0.68, WHITE, 1)
    put_text(frame, "Snapshot: 09 Dec 2011  |  Currency: GBP  |  5 customer segments", 64, 339, 0.53, MUTED, 1)
    put_text(frame, "Python pipeline  +  Oracle SQL package  +  Power BI build specification", 64, 430, 0.52, TEAL, 1)
    slides.append(frame)

    frame = base_slide("01  Data quality", "A traceable cleaning pipeline", "Completed purchases only; excluded invalid and cancelled rows are documented")
    stat_card(frame, 64, 245, "Raw transaction lines", "541,909")
    stat_card(frame, 334, 245, "Cleaned purchase lines", "392,692", "72.46% retained")
    stat_card(frame, 64, 420, "Valid customers", "4,338")
    stat_card(frame, 334, 420, "Cleaned revenue", "GBP 8.89M")
    slides.append(frame)

    frame = base_slide("02  RFM segmentation", "Five groups, one customer at a time", "Recency, distinct-order Frequency, and Monetary spend scored into quintiles")
    put_text(frame, "Champions", 72, 278, 0.72, TEAL, 2)
    put_text(frame, "1,087 customers  |  65.68% of revenue", 72, 323, 0.52, WHITE, 1)
    put_text(frame, "Every eligible customer receives one of five", 72, 414, 0.47, MUTED, 1)
    put_text(frame, "mutually exclusive RFM segments.", 72, 448, 0.47, MUTED, 1)
    fit_chart(frame, "02_rfm_segment_distribution.png")
    slides.append(frame)

    frame = base_slide("03  Retention risk", "Inactivity is an early-warning signal", "A non-contractual retail churn proxy based on days since last purchase")
    put_text(frame, "1,449", 72, 290, 1.35, TEAL, 2)
    put_text(frame, "customers inactive for more than 90 days", 72, 337, 0.47, WHITE, 1)
    put_text(frame, "GBP 1.03M", 72, 416, 0.94, WHITE, 2)
    put_text(frame, "their historical revenue (11.62% of total)", 72, 455, 0.44, MUTED, 1)
    put_text(frame, "Inactivity does not prove permanent churn.", 72, 530, 0.43, MUTED, 1)
    fit_chart(frame, "03_churn_activity_distribution.png")
    slides.append(frame)

    frame = base_slide("04  Next-best action", "Prioritize the 60 to 90 day window", "Target cooling-off customers before they cross the 90-day inactivity threshold")
    put_text(frame, "513", 72, 290, 1.35, TEAL, 2)
    put_text(frame, "customers currently at risk", 72, 337, 0.48, WHITE, 1)
    put_text(frame, "GBP 539,462", 72, 418, 0.86, WHITE, 2)
    put_text(frame, "historical spend to prioritize for win-back", 72, 458, 0.43, MUTED, 1)
    fit_chart(frame, "04_recency_distribution.png")
    slides.append(frame)

    frame = base_slide("05  Project toolkit", "Ready for cross-platform review", "Reproducible code, query pack, dashboard blueprint, and validation evidence")
    items = [
        "Python cleaning, RFM, and KPI pipeline",
        "Oracle DDL, CSV load controls, and analytical SQL",
        "Power BI DAX, theme, model diagram, and setup guide",
        "Controlled edge-case tests and 20-customer hand check",
    ]
    for index, item in enumerate(items):
        y = 270 + index * 68
        cv2.circle(frame, (82, y - 9), 8, TEAL, -1, cv2.LINE_AA)
        put_text(frame, item, 108, y, 0.55, WHITE, 1)
    put_text(frame, "The interactive .pbix still requires Power BI Desktop to assemble.", 64, 582, 0.47, MUTED, 1)
    slides.append(frame)
    return slides


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    slides = make_slides()
    writer = cv2.VideoWriter(str(OUTPUT), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (WIDTH, HEIGHT))
    if not writer.isOpened():
        raise RuntimeError("Could not open the MP4 encoder; install a working OpenCV build.")
    hold_frames, fade_frames = FPS * 4, 8
    for index, slide in enumerate(slides):
        for _ in range(hold_frames):
            writer.write(slide)
        if index + 1 < len(slides):
            next_slide = slides[index + 1]
            for step in range(1, fade_frames + 1):
                alpha = step / (fade_frames + 1)
                writer.write(cv2.addWeighted(slide, 1 - alpha, next_slide, alpha, 0))
    writer.release()
    if not OUTPUT.exists() or OUTPUT.stat().st_size == 0:
        raise RuntimeError(f"MP4 output was not created: {OUTPUT}")
    print(f"Created {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
