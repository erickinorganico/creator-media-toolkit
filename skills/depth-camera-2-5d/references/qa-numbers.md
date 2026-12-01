# Numeric QA for 2.5D moves

Run on every frame of a preview rendered without grain.

| Check | Fails if |
| --- | --- |
| Displacement | any plate point shifts more than 22 px against the plate at 1920 wide |
| Tear | stretch at a depth edge wider than 12 px (accept 23 px once) |
| Margin | the crop leaves the plate margin of 26 px, or the minimum zoom formula is violated |
| Elastic | the offset changes sign two frames in a row at the end of a pan (rubber band) |
| Wash | mean luma over 205 |
| Black | mean luma under 7 |
| Freeze | frame difference under 0.12 for more than 2 s on a shot that should move |

Method: compute per-frame differences on a downscaled grayscale copy, list the seconds that fail, then open the contact sheet and a close crop of each. Keep a table: second, error, cause, fix, verified.
