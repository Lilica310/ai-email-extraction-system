import json

with open("results.json","r",encoding="utf-8") as file_1:
    predictions = json.load(file_1)


with open("ground_truth.json","r",encoding="utf-8") as file_2:
    ground_truth = json.load(file_2)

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
                "error_type": "missing_prediction"
            }
        )
        continue

    if prediction_map[email_id]["status"] == "failed":
        errors.append(
                    {
                        "email_id": email_id,
                        "error_type": "failed_prediction"
                    }
                )
        continue
    
    predicted = prediction_map[email_id]["data"]

    for field in expected:
        if expected[field] == predicted[field]:
            correct_fields +=1
            record_correct_fields += 1
            


        else:
            error = {
                "email_id": email_id,
                "field": field,
                "expected": expected[field],
                "predicted": predicted[field]
            }
            errors.append(error)




    if record_correct_fields == len(expected):
        correct_records +=1


field_accuracy = correct_fields / total_fields
record_accuracy = correct_records / total_records
            
report = {
    "total_records": total_records,
    "correct_records": correct_records,
    "record_accuracy": record_accuracy,
    "total_fields": total_fields,
    "correct_fields": correct_fields,
    "field_accuracy": field_accuracy,
    "errors": errors
}

with open("evaluation_report.json","w",encoding="utf-8") as file:
    json.dump(report,file,ensure_ascii=False, indent=4)

print("Exported information successfully.")