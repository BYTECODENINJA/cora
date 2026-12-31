"""Serialize recommendation results as JSON, CSV, or Markdown."""

from __future__ import annotations

import csv
import io
import json

from app.schemas.tasks import RunSyncResponse


def export_json(result: RunSyncResponse) -> str:
    payload = {
        "status": result.status,
        "prompt": result.prompt,
        "start_url": result.start_url,
        "final_url": result.final_url,
        "final_title": result.final_title,
        "message": result.message,
        "sources_used": result.sources_used,
        "items": [item.model_dump(mode="json") for item in result.items],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def export_csv(result: RunSyncResponse) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["title", "url", "summary", "price", "shipping_fee", "delivered_total", "source_site"])
    for item in result.items:
        writer.writerow(
            [
                item.title,
                str(item.url),
                item.summary or "",
                item.price or "",
                item.shipping_fee or "",
                item.delivered_total or "",
                item.source_site or "",
            ],
        )
    return buffer.getvalue()


def export_markdown(result: RunSyncResponse) -> str:
    lines = [
        "# Research results",
        "",
        f"**Prompt:** {result.prompt}",
        "",
        f"**Page:** [{result.final_title}]({result.final_url})",
        "",
    ]
    if result.message:
        lines.extend([f"*{result.message}*", ""])
    if not result.items:
        lines.append("_No links extracted._")
        return "\n".join(lines) + "\n"
    lines.append("## Links")
    lines.append("")
    for item in result.items:
        lines.append(f"- [{item.title}]({item.url})")
        if item.summary:
            lines.append(f"  - {item.summary}")
        if item.price or item.shipping_fee or item.delivered_total or item.source_site:
            meta = " · ".join(
                p for p in (
                    f"Item: {item.price}" if item.price else None,
                    f"Shipping: {item.shipping_fee}" if item.shipping_fee else None,
                    f"Total: {item.delivered_total}" if item.delivered_total else None,
                    item.source_site,
                ) if p
            )
            lines.append(f"  - {meta}")
    return "\n".join(lines) + "\n"
