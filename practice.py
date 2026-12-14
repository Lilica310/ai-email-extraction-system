# test_data = [
#     None,
#     123,
#     "Hello",
#     {},
#     {"email_id": "EMAIL-001", "content": "Hello"}
# ]

# dict_count = 0
# non_dict_count = 0

# for data in test_data:
#     if isinstance(data,dict):
#         dict_count += 1
#     else:
#         non_dict_count += 1

# print(f"""
#     Dictionary count: {dict_count}
#     Nondictionary count: {non_dict_count}
# """)


expected = {
    "name": "David",
    "company": "Ocean Travel",
    "budget_range": None,
    "service": "AI chatbot development"
}

predicted = {
    "name": "David",
    "company": "Ocean Travel",
    "budget_range": None,
    "service": "AI chatbot"
}

total_fields = 0
correct_fields = 0

for field in expected:
    if expected[field] == predicted[field]:
        correct_fields +=1

    total_fields += 1

print(total_fields)
print(correct_fields)
print(f"Field-level accuracy: {correct_fields / total_fields:.2%}")

