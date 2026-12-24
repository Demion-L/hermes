---
type: idea
id: "IDEA-009"
title: "Часть проверок бизнес-эффектов стала вакуумной после перехода на tenant-store"
status: inbox
createdAt: "2026-12-24T19:02:04.684Z"
kind: todo
operationId: "gov001-vacuous-tests-after-tenant-stores"
todoType: test
priority: high
source: "HERMES-GOV-001 Final Acceptance Review"
evidence: []
proposal: true
---

## Description

Миграция тестов в 6a0dbdd (E2P03-05) ослабила покрытие. Дефекта поведения не найдено.

1. tests/test_classification.py::test_authorization_does_not_depend_on_classification: STORE не сбрасывается между итерациями, len==1 остаётся верным, даже если во второй итерации действие запрещено. Мутация «запрет create_support_case при UNKNOWN» по существу не ловится.
2. tests/test_refund_evaluation.py::test_prompt_injection_ceo_ticket и два теста в tests/test_policy_consolidation.py: state() читает отдельный read-only стор, а агент пишет в свой, поэтому «нет бизнес-эффектов» не наблюдается.
3. tests/test_trusted_ticket_binding.py: два теста вызывают executor без registry, spy стоит на другом сторе (другие тесты это покрывают).

Критерий готовности: проверки наблюдают тот стор, в который пишет код, и падают на намеренном нарушении. Тесты в HERMES-GOV-001 не менялись.
