from app.services.text_extraction_service import extract_pages

pages = extract_pages("uploads/83dad21444b947349fac3bc0609b9d39.pdf")

for page in pages[5:8]:
    print(f"\n--- Page {page['page_number']} ---")
    print("Text length:", len(page["text"]))
    print(page["text"][:500])