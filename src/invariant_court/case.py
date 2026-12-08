# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Case:
    target: str
    kind: str
    detail: str
    inputs: dict[str, str] = field(hash=False)
    message: str = ""

    @property
    def fingerprint(self) -> str:
        key = f"{self.target}|{self.kind}|{self.detail}"
        return hashlib.sha256(key.encode()).hexdigest()[:12]

    def to_dict(self) -> dict[str, Any]:
        d = {
            "target": self.target,
            "kind": self.kind,
            "detail": self.detail,
            "inputs": self.inputs,
            "message": self.message,
        }
        d["fingerprint"] = self.fingerprint
        return d

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Case:
        return cls(
            target=d["target"],
            kind=d["kind"],
            detail=d["detail"],
            inputs=d["inputs"],
            message=d.get("message", ""),
        )

    def scenario(self) -> str:
        func_name = self.target.split(":")[1]
        args = ", ".join(f"{k}={v}" for k, v in self.inputs.items())
        if self.kind == "crash":
            return f"Calling {func_name}({args}) raised {self.detail}: {self.message}."
        else:
            return f"Calling {func_name}({args}) broke the rule '{self.detail}': {self.message}."
