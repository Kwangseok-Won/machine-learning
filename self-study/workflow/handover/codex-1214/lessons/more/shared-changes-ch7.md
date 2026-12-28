# Changes to files of the kit that existed before (job ch7)

- render.py: FENCES has "xml": "XML" and "yaml": "YAML"; the docstring line on ``` names them.
- README.md: one row of the table of code syntax names xml and yaml.
- terms.tsv: ten lines at the end (a comment line "# ros2_control(7장)" and nine rows: hardware interface, controller manager, state interface, claim, overrun, jitter, tolerance, broadcaster, mock). `tolerance` has "-" in the column first, because lessons/in-context-imitation.md writes 허용 오차 without the English.
- converted.json: the entries convert.py wrote for ros2-control (lesson and eight figures; two of the figures were deleted afterwards).
- STATE.md: one section at the end.
- New: more/ch7.md, lessons/ros2-control.md, figures/ros2-control/ (6), code/ros2-control/ (2 programs with outputs), check/ros2-control.md and .py, out/ch7.html.
- check/look.js was not changed: it looks for the parts in the contents list of the kit's own pages and stops on a chapter page. The run used the copy <job>/look-base.js (from job ch9).
