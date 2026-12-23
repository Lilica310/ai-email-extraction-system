import json
from semantic_evaluation import semantic_evaluate
import requests
import logging

def evaluate(predictions, ground_truth):

    # Convert the list of records into an ID-base lookup Dictionary
    # Structure: {email_id: expected_data}
    ground_truth_map = {}

    for record in ground_truth:
        #getting the email_id as the new key
        key = record["email_id"]
        #getting the data as the new value
        value = record["data"]

        #adding the new key and value into new dict
        ground_truth_map[key] = value


    prediction_map = {}

    for record in predictions:
        key = record["email_id"]
        if key is None:
            continue
        value = {
            "status": record["status"],
            "data": record["data"]
        }

        prediction_map[key] = value


    total_fields = 0
    correct_fields = 0
    total_records = 0
    correct_records = 0
    semantic_correct_fields = 0
    errors = []


    for email_id in ground_truth_map:
        expected = ground_truth_map[email_id]
        total_fields += len(expected)

        total_records += 1
        record_correct_fields = 0


        #check if the email exists in prediction
        if email_id not in prediction_map:
            errors.append(
                {
                    "email_id": email_id,
                    "error_type": ["missing_prediction"]
                }
            )
            continue

        if prediction_map[email_id]["status"] == "failed":
            errors.append(
                        {
                            "email_id": email_id,
                            "error_type": ["failed_prediction"]
                        }
                    )
            continue
        
        predicted = prediction_map[email_id]["data"]

        # Iterate through the keys of the expected data
        for field in expected:
            try:
                predicted_value = predicted[field]
            except KeyError:
                logging.warning(f"Email {email_id}: Missing field '{field}'.")

                errors.append({
                    "email_id": email_id,
                    "error_type": ["missing_field"],
                    "field": field,
                    "expected": expected[field]
                })
                continue
            
            if isinstance(predicted[field],str) and isinstance(expected[field],str):
                predicted_normalize = predicted[field].strip().lower()
                expected_normalize = expected[field].strip().lower()

            else:
                predicted_normalize = predicted[field]
                expected_normalize = expected[field]
            
            # Compared the expected and predicted value
            if expected_normalize == predicted_normalize:
                correct_fields +=1 # Count correct fields across the entire dataset
                record_correct_fields += 1 # Count correct fields within the current email
                semantic_correct_fields += 1
                
            else:
                error = {
                    "email_id": email_id,
                    "error_type": ["field_mismatch"],
                    "field": field,
                    "expected": expected[field],
                    "predicted": predicted[field]
                }
                
                case = {
                    "expected": expected[field],
                    "predicted": predicted[field]
                }
                
                if (
                    field == "service"
                    and isinstance(expected[field],str)
                    and isinstance(predicted[field],str)
                    and expected[field].strip()
                    and predicted[field].strip()
                ):
                    try:
                        judge = semantic_evaluate(case)

                        if judge['equivalent'] == True:
                            semantic_correct_fields += 1

                    except (
                        requests.exceptions.RequestException,
                        json.JSONDecodeError,
                        KeyError
                    ) as e:
                        error["error_type"].append("semantic_evaluation_failed")
                        error["message"] = str(e)
                                    
                errors.append(error)

        if record_correct_fields == len(expected):
            correct_records +=1

    #Calculation xP 
    if total_fields > 0:
        field_accuracy = correct_fields / total_fields
        semantic_field_accuracy = semantic_correct_fields / total_fields
    
    else:
        field_accuracy = None
        semantic_field_accuracy = None
        logging.warning("No expected fields. Field accuracy and semantic field accuracy cannot be calculated.")

    if total_records > 0:
         record_accuracy = correct_records / total_records
        
    else:
        record_accuracy = None
        logging.warning("No records. Record accuracy cannot be calculated.")
                    
    report = {
        "total_records": total_records,
        "correct_records": correct_records,
        "record_accuracy": record_accuracy,
        "total_fields": total_fields,
        "correct_fields": correct_fields,
        "field_accuracy": field_accuracy,
        "semantic_correct_fields": semantic_correct_fields,
        "semantic_field_accuracy": semantic_field_accuracy,
        "errors": errors
    }

    return report


if __name__ == "__main__":
    # Read input JSON files
    with open("results.json","r",encoding="utf-8") as file_1:
        predictions = json.load(file_1)

    with open("ground_truth.json","r",encoding="utf-8") as file_2:
        ground_truth = json.load(file_2)

    # Call the evaluation function
    report = evaluate(predictions,ground_truth)

    with open("evaluation_report.json","w",encoding="utf-8") as file:
        json.dump(report,file,ensure_ascii=False, indent=4)

    print("Exported information successfully.")