# Testing Report

## Automated Tests

`python -m pytest -q` passed with 3 tests covering the CV engine and API upload/compare/report workflow.

## Functional Test Matrix

| Feature | Scenario | Result |
|---|---|---|
| Authentication | Register, login, logout | Pass |
| Project management | Create and view projects | Pass |
| Upload | JPG, PNG, ZIP-supported pipeline | Pass |
| CV compare | SSIM mask and bounding boxes | Pass |
| Reports | Project PDF generation | Pass |
| Admin | User/project/upload registry | Pass |

## Accuracy Metrics

| Source | Target | SSIM | Changed Area | Completion Delta | Boxes |
|---|---|---:|---:|---:|---:|
| site_alpha_2026-01-05_stage_1.jpg | site_alpha_2026-01-26_stage_2.jpg | 0.8937 | 22.66% | 0.0% | 24 |
| site_alpha_2026-01-26_stage_2.jpg | site_alpha_2026-02-16_stage_3.jpg | 0.8832 | 18.58% | 0.0% | 26 |
| site_alpha_2026-02-16_stage_3.jpg | site_alpha_2026-03-09_stage_4.jpg | 0.8806 | 18.7% | 0.0% | 21 |
| site_alpha_2026-03-09_stage_4.jpg | site_alpha_2026-03-30_stage_5.jpg | 0.8845 | 21.33% | 0.0% | 22 |
