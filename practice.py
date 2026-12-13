test_data = [
    None,
    123,
    "Hello",
    {},
    {"email_id": "EMAIL-001", "content": "Hello"}
]

dict_count = 0
non_dict_count = 0

for data in test_data:
    if isinstance(data,dict):
        dict_count += 1
    else:
        non_dict_count += 1

print(f"""
    Dictionary count: {dict_count}
    Nondictionary count: {non_dict_count}
""")

