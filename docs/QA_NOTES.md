# QA Notes

## Completed Checks

- Backend unit and functional tests: `python -m pytest -q` passed.
- Frontend production build: `npm run build` passed.
- Synthetic dataset generation completed.
- Demo database seeding completed.
- Browser screenshots captured from the running local application.
- University report generated as DOCX and PDF.
- Presentation generated as editable PPTX and PDF from rendered slide previews.

## Document Render Note

The DOCX render helper was attempted. The bundled runtime reached the conversion step, but LibreOffice/soffice was not available in the local PATH, so DOCX-to-PNG visual rendering could not be completed on this machine. A matching PDF report was generated directly with ReportLab and contains the same report structure, figures, screenshots, and page flow for review.
