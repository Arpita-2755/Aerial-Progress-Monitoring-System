# AI and Computer Vision Pipeline

The pipeline uses deterministic, explainable computer vision so it can be defended in a university viva. Image alignment is performed with ORB keypoints and homography estimation. The aligned images are compared using Structural Similarity Index (SSIM), which produces both a similarity score and a per-pixel difference map. The map is thresholded, cleaned with morphological operations, and converted into changed-region contours.

Completion estimation uses a heuristic model based on built-area coverage, edge density, visible soil coverage, and optional YOLOv8 object detections. This makes the estimate transparent and easy to improve when annotated data becomes available.

Mathematical summary:

`SSIM(x, y) = ((2 mu_x mu_y + C1)(2 sigma_xy + C2)) / ((mu_x^2 + mu_y^2 + C1)(sigma_x^2 + sigma_y^2 + C2))`

Changed area percentage:

`changed_area = changed_pixels / total_pixels * 100`

Completion heuristic:

`completion = clamp(220*built_coverage + 260*edge_density - 16*soil_coverage + detector_bonus, 0, 100)`
