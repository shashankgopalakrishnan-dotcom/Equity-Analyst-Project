"""Render a report from supplied results; does not discover or rank names."""


def _show(value):
    return "not available" if value is None or value == "" else str(value)


def _row(item):
    points = ", ".join(f"{name}: {_show(value)}" for name, value in item.get("points", {}).items()) or "not available"
    return (f"{_show(item.get('name'))} | {_show(item.get('parent'))} | "
            f"distributed {_show(item.get('distribution_date'))} | "
            f"window ends {_show(item.get('window_end'))} | "
            f"{_show(item.get('price'))} on {_show(item.get('price_date'))} | "
            f"points: {points}")


def make_report(run_date, price_date, index_date, ranked, watch, dropped, unranked, limitations):
    lines = [f"Run date: {_show(run_date)} | Price date: {_show(price_date)} | Index date: {_show(index_date)}",
             "", "## Ranked names"]
    lines.extend(f"{rank}. {_row(row)} | total: {_show(row.get('total'))}" for rank, row in enumerate(ranked, 1))
    lines.extend(["", "## Watch list"])
    lines.extend(f"{_show(row.get('name'))} | {_show(row.get('stage'))}" for row in watch)
    lines.extend(["", "## Dropped"])
    lines.extend(f"{_show(row.get('name'))} | {_show(row.get('reason'))} | filing: {_show(row.get('filing'))}" for row in dropped)
    lines.extend(["", "## Unranked"])
    lines.extend(f"{_row(row)} | reason: {_show(row.get('reason'))}" for row in unranked)
    lines.extend(["", "## Limitations"])
    lines.extend(str(item) for item in limitations)
    lines.extend(["", "screens, not recommendations"])
    return "\n".join(lines)
