"""Runs the agent pipeline in order, one agent per stage."""

import importlib
from pathlib import Path

from .agents.feasibility.agent import feasibility_data_source
from .checkpoints import record_stage, stage_is_complete
from .logging_setup import bind_folder_logger, log_dir_for_paper

AGENT_MODULES = {
    "reader": ("second_look.agents.reader.agent", "ReaderAgent"),
    "feasibility": ("second_look.agents.feasibility.agent", "FeasibilityAgent"),
    "data": ("second_look.agents.data.agent", "DataAgent"),
    "strategy": ("second_look.agents.strategy.agent", "StrategyAgent"),
    "backtester": ("second_look.agents.backtester.agent", "BacktesterAgent"),
    "interpreter": ("second_look.agents.interpreter.agent", "InterpreterAgent"),
    "writer": ("second_look.agents.writer.agent", "WriterAgent"),
}


def run_pipeline(
    paper_dir: Path, config: dict, stages=None, force: bool = False
) -> None:
    # Agents run subprocesses with cwd inside the paper directory; a relative
    # paper_dir would then resolve against the wrong working directory.
    paper_dir = paper_dir.resolve()
    stages = stages or config["stages"]
    paper_dir.mkdir(parents=True, exist_ok=True)
    pipeline_log = bind_folder_logger(
        log_dir_for_paper(paper_dir, "pipeline"), "pipeline"
    )
    for stage in stages:
        module_name, class_name = AGENT_MODULES[stage]
        agent_cls = getattr(importlib.import_module(module_name), class_name)
        agent = agent_cls(paper_dir, config)
        if not force and stage_is_complete(paper_dir, stage, config):
            pipeline_log.info("stage_skipped", stage=stage)
            continue
        pipeline_log.info("stage_start", stage=stage)
        agent.log.info("stage_start", stage=stage)
        result = agent.run()
        agent.log.info("stage_done", stage=stage, result=result)
        pipeline_log.info("stage_done", stage=stage, result=result)
        record_stage(paper_dir, stage, config)
        if stage == "feasibility":
            _gate_on_data_source(paper_dir, pipeline_log)


def _gate_on_data_source(paper_dir: Path, pipeline_log) -> None:
    """Stop the pipeline when feasibility says Yahoo Finance data is not enough."""
    source = feasibility_data_source(paper_dir)
    if source == "alternative":
        pipeline_log.error(
            "pipeline_stopped",
            reason="alternative_data_required",
            detail="See 02_feasibility.md 'Yahoo Finance data plan' for what is missing.",
        )
        raise RuntimeError(
            "The feasibility report concluded this paper requires data Yahoo "
            "Finance and the Kenneth French Data Library cannot provide "
            "(data_source: alternative). The pipeline stopped before data "
            "acquisition. See 02_feasibility.md, section 'Data acquisition "
            "plan', for what is missing."
        )
    if source == "unknown":
        pipeline_log.warning(
            "data_source_marker_missing",
            detail="Feasibility report has no data_source marker; proceeding.",
        )
