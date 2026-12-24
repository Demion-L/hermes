---
type: idea
id: "IDEA-008"
title: "Статические стражи не видят код, перенесённый в hermes_capabilities/supportops"
status: inbox
createdAt: "2026-12-24T18:59:20.364Z"
kind: todo
operationId: "gov001-static-guards-after-extraction"
todoType: test
priority: medium
source: "HERMES-GOV-001 Final Acceptance Review"
evidence: []
proposal: true
---

## Description

После извлечения capability (E2P02-05) две регрессионные проверки по-прежнему смотрят только в src/supportops_agent.

1. tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits: числа окна возврата (30/40/45) не должны появляться вне policy.py. 9 файлов hermes_capabilities/supportops не сканируются.
2. tests/test_package_layering.py::test_dependencies_point_only_downwards: из слоёв убраны tools и runtime. Направление зависимостей внутри SupportOps (tools/authorization/executor не импортируют agent) не проверяется.

На 2026-12-24 оба свойства соблюдаются (проверено чтением, разовым сканированием). Дефекта поведения нет, потеряно регрессионное покрытие.

Критерий готовности: обе проверки охватывают перенесённый код и падают на намеренном нарушении. Тесты в HERMES-GOV-001 не менялись.
