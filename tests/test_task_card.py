from artel import prompts
from artel.manager import Manager, new_kernel
from artel.project import DEFAULT_CONFIG, Project, deep_merge


def test_task_card_keeps_local_context_without_project_goal(tmp_path, monkeypatch):
    monkeypatch.setenv("ARTEL_HOME", str(tmp_path / "home"))
    cfg = deep_merge(DEFAULT_CONFIG, {"provider": "scripted"})
    project = Project.create("Produce CODE_REVIEW.md and IMPROVEMENTS.md", cfg, name="scope")
    board = project.board
    kernel = new_kernel(cfg)
    manager = Manager(kernel, project)
    try:
        dep = board.add_task("Prepare input", assignee="Ada")
        board.update(dep, status="done", result="Source ready")
        tid = board.add_task("Inventory", "Inspect calc.py", criteria=["Record line count"],
                             checks=["test -s notes_structure.md"], depends_on=[dep])
        board.comment(tid, "reviewer", "Include SHA256")
        task = board.get(tid)
        for history in (True, False):
            card = manager.task_card(task, include_feedback=history)
            assert project.goal not in card
            assert "<goal>" not in prompts.TASK_CARD
            for field in (tid, "Inventory", "Inspect calc.py", "Record line count",
                          "test -s notes_structure.md", "Source ready", "Attempt 1"):
                assert field in card
            assert ("Include SHA256" in card) == history
    finally:
        manager.pool.shutdown()
        kernel.shutdown(reason="test")
        board.close()
