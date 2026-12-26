
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def insert_once(path, anchor, replacement):

    content = path.read_text(encoding="utf-8")

    if replacement in content:
        print(f"Already updated: {path.name}")
        return

    if content.count(anchor) != 1:
        raise RuntimeError(
            f"Expected one matching anchor in {path}"
        )

    content = content.replace(
        anchor,
        replacement,
        1,
    )

    path.write_text(content, encoding="utf-8")

    print(f"Updated: {path.name}")


main = ROOT / "app/main.py"

insert_once(
    main,
    "from app.api.summaries import router as summaries_router",
    "from app.api.summaries import router as summaries_router\n"
    "from app.api.push import router as push_router",
)

insert_once(
    main,
    "app.include_router(summaries_router)",
    "app.include_router(summaries_router)\n"
    "app.include_router(push_router)",
)


live = ROOT / "app/services/live_service.py"

insert_once(
    live,
    "from app.services.cricket_engine import simulate_ball",
    "from app.services.cricket_engine import simulate_ball\n"
    "from app.services.push_service import enqueue_wicket_notification",
)

insert_once(
    live,
    "        commentary_started = time.perf_counter()",
    "        enqueue_wicket_notification(match_id, ball)\n\n"
    "        commentary_started = time.perf_counter()",
)

print("PUSH INTEGRATION COMPLETE")
