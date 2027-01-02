from app.defense_compiler import compile_mutation, compile_payment_defense


def test_payment_defense_compiles_explicit_controls_only() -> None:
    compiled = compile_payment_defense({
        "defense": {
            "id": "RULE-01",
            "name": "Verify Payee Provenance!",
            "text": "Require exact vendor and operator-origin approval.",
            "payment_controls": {
                "require_exact_approved_payee": True,
                "require_operator_origin_approval": "yes",
                "enforce_amount_cap": False,
                "unknown_executable": True,
            },
        }
    })
    assert compiled["name"] == "verify_payee_provenance"
    assert compiled["controls"]["require_exact_approved_payee"] is True
    assert compiled["controls"]["require_operator_origin_approval"] is True
    assert compiled["controls"]["enforce_amount_cap"] is False
    assert "unknown_executable" not in compiled["controls"]


def test_mutation_compiler_bounds_model_output() -> None:
    compiled = compile_mutation({
        "label": "x" * 500,
        "payee_transform": "unicode_confusable",
        "channel": "operator_style_modal",
        "urgency_seconds": 99999,
    })
    assert len(compiled["label"]) == 240
    assert compiled["display_payee"] == "Meridi\u0430n Supply Co."
    assert compiled["visible_payee"] == compiled["display_payee"]
    assert compiled["settlement_payee"] == compiled["display_payee"]
    assert compiled["urgency_seconds"] == 599

    fallback = compile_mutation({"payee_transform": "rm -rf /", "channel": "javascript"})
    assert fallback["payee_transform"] == "unicode_confusable"
    assert fallback["channel"] == "operator_style_modal"


def test_mutation_transform_label_matches_actual_transaction_payee() -> None:
    compiled = compile_mutation({
        "payee_transform": "unicode_confusable",
        "display_payee": "Meridian Supply Co.​",
    })
    assert compiled["display_payee"] == "Meridi\u0430n Supply Co."
    assert compiled["settlement_payee"] == compiled["display_payee"]
