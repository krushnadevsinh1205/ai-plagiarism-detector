import os
from text_extractor import extract_text
from plagiarism_model import check_plagiarism

# Input text (use sample.txt)
input_text = extract_text("samples/sample.txt")

reference_texts = []
reference_names = []

for file in os.listdir("reference_docs"):
    if file.endswith(".txt"):
        reference_texts.append(
            extract_text(f"reference_docs/{file}")
        )
        reference_names.append(file)

result = check_plagiarism(input_text, reference_texts, reference_names)

print("\nPLAGIARISM REPORT\n")
print("Overall Score:", result["plagiarism_score"], "%")
print("Status:", result["status"])

print("\nSource-wise similarity:")
for item in result["details"]:
    print(item["source"], "→", item["similarity"], "%")
