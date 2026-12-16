from modules.dataset_guidance import get_condition_guidance

condition = "Cardiac arrest"

print("\n========== PATIENT EMERGENCY GUIDANCE ==========")
print("Patient condition:", condition)

result = get_condition_guidance(condition)

if result:
    print("\nMatching dataset question:")
    print(result["question"])

    print("\nFirst-aid guidance:")
    print(result["guidance"])

    print("\nMatching score:", result["score"])
else:
    print("No matching guidance found in the dataset.")