#!/usr/bin/env python3
"""Write a starting spec for one kind of explainer. Python 3.8+, standard library only.

Usage:
  python3 new.py KIND OUT.json [--title "..."]

KIND is one of:
  code-walkthrough  one example input through real code: call flow, exact lines, data at each step, output
  pr-change         what a pull request changes: one input through the old path, then the new one
  topic             a concept, taught concrete-first with one running example
  algorithm         an algorithm on one small input: the data structure changing step by step
  system-flow       one request or event across services, queues and stores
  comparison        two or three options on the same example, side by side
  incident          what happened, in order, and why: a timeline on the system's diagram

Every "TODO" in the output is a field to fill. `check.py` reports each one until it is gone.
"""
import json
import sys
from pathlib import Path

KINDS = ["code-walkthrough", "pr-change", "topic", "algorithm", "system-flow", "comparison", "incident"]

STEP = {
    "lead": "TODO one sentence: what happens in this step, to what",
    "points": ["TODO why it happens, or what it changes, with the real value"],
    "focus": ["a"],
    "move": [{"from": "a", "to": "b", "label": "TODO real value"}],
    "wire": {
        "from": "a", "to": "b",
        "moving": "TODO what, and how much",
        "form": "TODO what it looks like now (an object, JSON text, bytes, a row)",
        "carriedBy": "TODO the mechanism (a function call, HTTP over TCP, a queue client)",
        "payload": {"TODO": "the real data at this step"},
    },
}

PLANS = {
    "code-walkthrough": [("TODO the flow, named the way a reader would search for it", True)],
    "pr-change": [("TODO before: how the old code handled the example", True), ("TODO after: what the change does differently", True)],
    "topic": [("TODO the case the reader has met", True), ("TODO the mechanism behind it", True), ("TODO what to do about it in code or config", False)],
    "algorithm": [("TODO the idea in one picture", True), ("TODO the algorithm on the example input", True)],
    "system-flow": [("TODO the request end to end", True), ("TODO when a part fails", True)],
    "comparison": [("TODO option A on the example", True), ("TODO option B on the same example", True), ("TODO which to choose, and when", False)],
    "incident": [("TODO what users saw", True), ("TODO the cause, in order", True), ("TODO the fix and what prevents a repeat", False)],
}


def section(title, with_scene, i, kind):
    sec = {
        "id": f"part-{i}",
        "title": title,
        "blocks": [
            {"label": "TODO two to four words", "lead": "TODO what it is, in one sentence", "points": ["TODO"]},
            {"label": "TODO why it matters", "lead": "TODO what it costs or changes for the reader", "points": ["TODO"], "takeaway": "TODO the one thing to remember"},
        ],
    }
    if with_scene:
        scene = {
            "title": "TODO six words at most",
            "nodes": [
                {"id": "a", "label": "TODO", "sub": "TODO detail", "kind": "actor", "col": 0, "row": 0},
                {"id": "b", "label": "TODO", "sub": "TODO detail", "kind": "service", "col": 1, "row": 0},
                {"id": "c", "label": "TODO", "sub": "TODO detail", "kind": "store", "col": 2, "row": 0},
            ],
            "edges": [{"from": "a", "to": "b"}, {"from": "b", "to": "c"}],
            "steps": [json.loads(json.dumps(STEP)), json.loads(json.dumps(STEP).replace('"a"', '"x"').replace('"b"', '"c"').replace('"x"', '"b"'))],
        }
        if kind in ("code-walkthrough", "pr-change"):
            scene["code"] = {"from": "TODO/path/to/file.py", "lines": "1-60", "url": "https://github.com/OWNER/REPO/blob/COMMIT_SHA/path/to/file.py"}
            if kind == "pr-change":
                scene["code"]["rev"] = "TODO base sha" if i == 1 else "TODO head sha"
            for s in scene["steps"]:
                s["code"] = {"lines": "TODO 12-18"}
        if kind == "algorithm":
            scene["nodes"] = [{"id": "arr", "label": "nums", "kind": "plain", "col": 0, "row": 0, "cells": ["2", "7", "11", "15"]}]
            scene["edges"] = []
            scene["steps"] = [
                {"lead": "TODO", "set": {"arr": {"tint": {"0": "active"}}}, "wire": {"moving": "TODO", "form": "TODO", "carriedBy": "TODO", "payload": {"i": 0}}},
                {"lead": "TODO", "set": {"arr": {"tint": {"0": "off", "1": "active"}}}, "wire": {"moving": "TODO", "form": "TODO", "carriedBy": "TODO", "payload": {"i": 1}}},
            ]
        sec["scene"] = scene
    return sec


def main(argv):
    if len(argv) < 3 or argv[1] not in KINDS:
        print(__doc__)
        return 2
    kind, out = argv[1], Path(argv[2])
    title = argv[argv.index("--title") + 1] if "--title" in argv else "TODO a title a reader would search for"
    if out.exists():
        print(f"error: {out} exists; pick another name", file=sys.stderr)
        return 2
    spec = {
        "kind": kind,
        "title": title,
        "summary": "TODO one sentence: what the reader will understand at the end",
        "example": "TODO the one running example, used on every step",
        "sources": ["https://TODO-official-docs.example/"],
        "glossary": {"TODO term": "TODO one or two plain sentences, using the running example"},
        "sections": [section(t, s, i + 1, kind) for i, (t, s) in enumerate(PLANS[kind])],
        "questions": [
            {"q": "TODO a new case: what happens if ...?", "a": "TODO"},
            {"q": "TODO a diagnosis or a choice", "a": "TODO"},
        ],
        "references": [{"title": "TODO", "url": "https://TODO-official-docs.example/page"}],
    }
    if kind in ("code-walkthrough", "pr-change", "algorithm"):
        spec["trace"] = {"input": {"TODO": "the one example input"}, "output": {"TODO": "the final output, from a real run"}}
        if kind == "pr-change":
            spec["trace"]["before"] = {"TODO": "what the base commit returned for the same input"}
    out.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(out.resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
