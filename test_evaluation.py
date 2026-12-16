from embedding_experiment import cosine_similarity
from evaluate import evaluate

test_cases = [
    [[1,0],[1,0],1.0],
    [[1,0],[0,1],0],
    [[1,0],[-1,0],-1.0]
]

case_success = 0
case_fail = 0

for i,case in enumerate(test_cases,start=0):
    expected = case[2]
    predicted = cosine_similarity(case[0],case[1])
    try:
        assert predicted == expected, "Unexpected result"
        case_success += 1

    except AssertionError as e:
        case_fail += 1

    i += 1

print(f"""
    Total case: {i}
    Passed: {case_success}
    Failed: {case_fail}
""")

if case_success == i:
    print("All cosine similarity tests passed.")


# Testing evaluate fuction
ground_truth = [
    {
        "email_id": "TEST-001",
        "data": {
            "name": "David",
            "company": "Ocean Travel",
            "budget_range": None,
            "service": "AI chatbot"
        }
    }
]


test_cases = [
    {
        "case_name": "Exact Match",
        "predictions": [
            {
                "email_id": "TEST-001",
                "status": "success",
                "data": {
                    "name": "David",
                    "company": "Ocean Travel",
                    "budget_range": None,
                    "service": "AI chatbot"
                }
            }
        ],
        "expected_field_accuracy": 1.0,
        "expected_record_accuracy": 1.0,
        "expected_errors": []
    },
    {
        "case_name": "Normalized Match",
        "predictions": [
            {
                "email_id": "TEST-001",
                "status": "success",
                "data": {
                    "name": "  DAVID  ",
                    "company": "ocean travel",
                    "budget_range": None,
                    "service": "AI CHATBOT"
                }
            }
        ],
        "expected_field_accuracy": 1.0,
        "expected_record_accuracy": 1.0,
        "expected_errors": []
    },
    {
        "case_name": "Field Mismatch",
        "predictions": [
            {
                "email_id": "TEST-001",
                "status": "success",
                "data": {
                    "name": "Sarah",
                    "company": "Ocean Travel",
                    "budget_range": None,
                    "service": "AI chatbot"
                }
            }
        ],
        "expected_field_accuracy": 0.75,
        "expected_record_accuracy": 0.0,
        "expected_errors": ["field_mismatch"]
    },
    {
        "case_name": "Missing Prediction",
        "predictions": [],
        "expected_field_accuracy": 0.0,
        "expected_record_accuracy": 0.0,
        "expected_errors": ["missing_prediction"]
    },
    {
        "case_name": "Failed Prediction",
        "predictions": [
            {
                "email_id": "TEST-001",
                "status": "failed",
                "data": None
            }
        ],
        "expected_field_accuracy": 0.0,
        "expected_record_accuracy": 0.0,
        "expected_errors": ["failed_prediction"]
    }
]

case_success = 0
case_fail = 0

for i,case in enumerate(test_cases,start=0):
    report = evaluate(case["predictions"], ground_truth)

    try:
        assert report["field_accuracy"] == case["expected_field_accuracy"]

        assert report["record_accuracy"] == case["expected_record_accuracy"]
        
        case_success += 1

    except AssertionError as e:
        case_fail += 1

    i += 1

print(f"""
    Total case: {i}
    Passed: {case_success}
    Failed: {case_fail}
""")


# Final semantic evaluation tests

semantic_test_cases = [
    {
        "case_name": "Semantic Difference",
        "predictions": [
            {
                "email_id": "TEST-001",
                "status": "success",
                "data": {
                    "name": "David",
                    "company": "Ocean Travel",
                    "budget_range": None,
                    "service": "Data analytics platform"
                }
            }
        ]
    },
    {
        "case_name": "Non-service Field Mismatch",
        "predictions": [
            {
                "email_id": "TEST-001",
                "status": "success",
                "data": {
                    "name": "Sarah",
                    "company": "Ocean Travel",
                    "budget_range": None,
                    "service": "AI chatbot"
                }
            }
        ]
    }
]

semantic_passed = 0
semantic_failed = 0

for case in semantic_test_cases:

    report = evaluate(case["predictions"], ground_truth)

    try:
        assert report["field_accuracy"] == 0.75
        assert report["record_accuracy"] == 0.0
        assert report["semantic_field_accuracy"] == 0.75

        # Ensure semantic evaluation did not fail due to an API error
        assert "semantic_evaluation_failed" not in report["errors"][0]["error_type"]

        semantic_passed += 1
        print(f"{case['case_name']}: PASSED")

    except AssertionError:
        semantic_failed += 1
        print(f"{case['case_name']}: FAILED")
        print(report)

print(f"""
    Total cases: {len(semantic_test_cases)}
    Passed: {semantic_passed}
    Failed: {semantic_failed}
""")

