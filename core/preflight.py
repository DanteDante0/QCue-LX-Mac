"""Pre-show Preflight validator checking Art-Net network, cue targets, and Card links."""

from __future__ import annotations

from dataclasses import dataclass
import ipaddress
from pathlib import Path
from typing import Iterable

from core.show_model import Show


@dataclass
class PreflightIssue:
    """Single validation finding surfaced by the Pre-Show Preflight dialog."""

    severity: str  # "error" | "warning" | "info"
    cue_number: str
    message: str


def run_preflight(
    show: Show,
    project_root: str | Path | None = None,
    available_display_count: int | None = None,
    probe_codecs: bool = False,
) -> list[PreflightIssue]:
    """Validate Art-Net config, control cue targets, and Trigger Card links."""
    del project_root, available_display_count, probe_codecs
    issues: list[PreflightIssue] = []

    # 1. Art-Net IP validation
    try:
        ipaddress.ip_address(show.settings.artnet_interface_ip)
    except ValueError:
        issues.append(
            PreflightIssue(
                severity="error",
                cue_number="Settings",
                message=f"Invalid Art-Net interface IP: '{show.settings.artnet_interface_ip}'.",
            )
        )

    for uni_key, target_ip in show.settings.artnet_targets.items():
        try:
            ipaddress.ip_address(target_ip)
        except ValueError:
            issues.append(
                PreflightIssue(
                    severity="error",
                    cue_number=f"Universe {uni_key}",
                    message=f"Invalid Art-Net target IP: '{target_ip}'.",
                )
            )

    # 2. Control cue target validation
    for cue in show.cues:
        if cue.type in ("start", "load", "stop", "goto"):
            if not cue.target_cue_id or show.get_cue(cue.target_cue_id) is None:
                issues.append(
                    PreflightIssue(
                        severity="error",
                        cue_number=cue.number or cue.name,
                        message=f"{cue.type.title()} cue '{cue.name}' references missing target_cue_id.",
                    )
                )

    # 3. Trigger Card links validation
    if isinstance(show.cards_grid, dict):
        valid_numbers = {str(c.number or "").strip() for c in show.cues if str(c.number or "").strip()}
        for slot in show.cards_grid.get("slots", []) or []:
            num = str(slot.get("cue_number", "")).strip()
            if not num or num in valid_numbers:
                continue
            r = int(slot.get("row", 0)) + 1
            c = int(slot.get("col", 0)) + 1
            label = str(slot.get("label", "")).strip() or f"Q{num}"
            issues.append(
                PreflightIssue(
                    severity="error",
                    cue_number=f"Card R{r}C{c}",
                    message=f"Card '{label}' references missing cue number '{num}'.",
                )
            )

    return issues


def summarize_issues(issues: Iterable[PreflightIssue]) -> tuple[int, int, int]:
    """Return (errors, warnings, infos) counts."""
    err = warn = info = 0
    for item in issues:
        if item.severity == "error":
            err += 1
        elif item.severity == "warning":
            warn += 1
        else:
            info += 1
    return err, warn, info
