# Testing report

API calls are mocked; no live API request was tested.

| Test case | Expected result | Actual result | Status |
|---|---|---|---|
| test_invalid_id[S999] | Invalid or missing IDs return an error | As expected | Pass |
| test_invalid_id[abc] | Invalid or missing IDs return an error | As expected | Pass |
| test_invalid_id[] | Invalid or missing IDs return an error | As expected | Pass |
| test_invalid_id[None] | Invalid or missing IDs return an error | As expected | Pass |
| test_status_tool | S004 is reported as failing | As expected | Pass |
| test_tool_invocation_and_usage | A tool call is executed, its result returned to the model, and usage summed | As expected | Pass |
| test_connection_error | Connection failures become a readable error | As expected | Pass |
| test_missing_key | A missing API key is reported | As expected | Pass |
| test_empty_question | Empty questions are rejected | As expected | Pass |
| test_no_documents | Without documents the assistant declines and uses no tokens | As expected | Pass |
| test_cost | 1M input at $2 plus 0.5M output at $4 costs $4 | As expected | Pass |
| test_reasoning_effort | The configured reasoning effort is sent with the request | As expected | Pass |
| test_loading | All four sample documents load | As expected | Pass |
| test_docx | Text is extracted from DOCX | As expected | Pass |
| test_pdf | Text is extracted from PDF | As expected | Pass |
| test_chunking | Chunks respect the size limit | As expected | Pass |
| test_upload_validation | Unsupported or empty uploads are rejected | As expected | Pass |
| test_retrieval[When do the final exams start?-10 January 2027-exam_regulations.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[When are the midterm exams?-8 to 19 November 2026-exam_regulations.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[What happens if I miss an examination?-Excuse within 3 working days, else zero-exam_regulations.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[Can I enter the exam hall late?-Not after 30 minutes-exam_regulations.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[How do I appeal a grade?-Within 7 days, 20 dollar fee-exam_regulations.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[What is the minimum passing grade?-60 out of 100-grading_policy.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[What score is needed for letter grade A?-90 or more-grading_policy.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[What happens if I fail a course?-Repeat it-grading_policy.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[What is academic probation?-Cumulative GPA below 2.0-grading_policy.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[How can I register for a course?-Portal, advisor approval, payment-registration_policy.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[How many credit hours can I register for?-12 to 18, up to 21 with GPA 3.5+-registration_policy.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[Until when can I withdraw from a course?-End of week 10-registration_policy.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[What is the minimum attendance?-75%-student_guidelines.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[What are the library opening hours?-Sunday to Thursday, 8:00 to 20:00-student_guidelines.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_retrieval[What are the graduation requirements?-132 credit hours, GPA 2.0-student_guidelines.txt] | The expected document is among the retrieved chunks | As expected | Pass |
| test_app_pages[Chatbot] | Each dashboard page renders without an exception | As expected | Pass |
| test_app_pages[Documents] | Each dashboard page renders without an exception | As expected | Pass |
| test_app_pages[Student analytics] | Each dashboard page renders without an exception | As expected | Pass |
| test_app_pages[Academic tools] | Each dashboard page renders without an exception | As expected | Pass |
| test_csv_loading | At least 20 students load from several courses | As expected | Pass |
| test_average | S001 averages 92.5 over two courses | As expected | Pass |
| test_grade[90-A] | Grade follows the configured thresholds | As expected | Pass |
| test_grade[89.5-B] | Grade follows the configured thresholds | As expected | Pass |
| test_grade[70-C] | Grade follows the configured thresholds | As expected | Pass |
| test_grade[60-D] | Grade follows the configured thresholds | As expected | Pass |
| test_grade[59.9-F] | Grade follows the configured thresholds | As expected | Pass |
| test_pass_fail | 60 passes and 59 fails | As expected | Pass |
| test_statistics | Top student is S006 and S004 is listed as failed | As expected | Pass |
| test_bad_marks | Out-of-range marks are rejected | As expected | Pass |
