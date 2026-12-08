# Taste evaluation set

30 to 50 examples rated by Gwen, each with a line from her. Every agent that judges images reads this first and explains why each example works or fails before it scores anything new.

Put each example image here with a row in `taste/ratings.csv`:

| Column | What goes in it |
|---|---|
| `file` | Image file name in this folder |
| `rating` | `excellent`, `potentially-excellent`, `interesting-wrong-material`, `reject` |
| `technical` | 1 to 5, edges and cleanliness |
| `artistic` | 1 to 5, would you collage with it |
| `note` | Your line on why |

Empty until Gwen rates the first set.
