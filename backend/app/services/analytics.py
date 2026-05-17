from datetime import timedelta

import numpy as np


def build_project_analytics(project):
    images = sorted(project.images, key=lambda image: image.capture_date)
    trend = [
        {
            "date": image.capture_date.isoformat(),
            "completion": round(float(image.completion_percent or 0), 2),
            "description": image.description,
        }
        for image in images
    ]
    completion_values = [item["completion"] for item in trend]
    latest = completion_values[-1] if completion_values else 0
    first = completion_values[0] if completion_values else 0
    delta = latest - first
    avg_step = 0
    if len(completion_values) > 1:
        avg_step = float(np.mean(np.diff(completion_values)))

    forecast = []
    if len(images) >= 2:
        x = np.arange(len(images))
        y = np.array(completion_values)
        slope, intercept = np.polyfit(x, y, 1)
        for offset in range(1, 5):
            date = images[-1].capture_date + timedelta(days=offset * 14)
            predicted = float(np.clip(intercept + slope * (len(images) - 1 + offset), 0, 100))
            forecast.append({"date": date.isoformat(), "completion": round(predicted, 2)})

    status = "Planning"
    if latest >= 90:
        status = "Near handover"
    elif latest >= 65:
        status = "Finishing phase"
    elif latest >= 35:
        status = "Structural progress"
    elif latest > 0:
        status = "Early works"

    return {
        "trend": trend,
        "forecast": forecast,
        "stats": {
            "total_images": len(images),
            "latest_completion": round(latest, 2),
            "overall_delta": round(delta, 2),
            "average_increment": round(avg_step, 2),
            "status": status,
            "remaining_percent": round(max(0, 100 - latest), 2),
        },
    }
