# Viva Notes

Important discussion points:

- SSIM is used because it measures structural similarity, not just raw pixel difference.
- ORB alignment reduces false changes caused by camera angle or drone position drift.
- Morphological operations remove noise and join fragmented changed regions.
- Bounding boxes provide explainability for the detected progress changes.
- Completion percentage is a transparent heuristic and can be replaced by a learned model when annotated construction progress labels are available.
- SQLite is selected for portability and university demonstration; the architecture can migrate to PostgreSQL.
