## Approach

This project uses a hybrid approach for PII detection. Structured entities such as email addresses, phone numbers, IP addresses, Social Security Numbers, credit card numbers, and dates of birth are detected using regular expressions. Unstructured entities such as person names, company names, and locations are detected using the spaCy Named Entity Recognition (NER) model (`en_core_web_sm`).

After detection, each PII value is replaced with a realistic synthetic value generated using the Faker library. A mapping is maintained so that repeated occurrences of the same original value are consistently replaced with the same synthetic value throughout the document.

## Tradeoffs

- Regular expressions provide high precision for structured PII but may miss uncommon formats.
- spaCy's NER model works well for names and organizations but may occasionally miss entities or incorrectly classify non-PII text as PII.
- Address detection is limited because complete postal addresses are difficult to identify reliably using a lightweight NER model.
- Context-based rules are used to reduce false positives, such as preventing ticket or order numbers from being detected as phone numbers and only identifying dates as dates of birth when relevant keywords (e.g., "DOB" or "Date of Birth") are present.