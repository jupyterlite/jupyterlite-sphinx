import unittest
from textwrap import dedent

from jupyterlite_sphinx._try_examples import examples_to_notebook


class TryExamplesPlotTests(unittest.TestCase):
    def test_inline_plot_becomes_one_unexecuted_code_cell(self):
        examples = dedent("""\
            >>> values = [1, 2, 3]
            >>> len(values)
            3

            Make a figure:

            .. plot::

                import matplotlib.pyplot as plt

                fig, ax = plt.subplots()
                for value in values:
                    ax.plot([0, 1], [0, value])
                plt.show()

            .. only:: html

                >>> html_only = True

            >>> sum(values)
            6
            """)

        notebook = examples_to_notebook(examples.splitlines())

        self.assertEqual(
            [cell.cell_type for cell in notebook.cells],
            ["code", "markdown", "code", "code"],
        )
        before, _, plot, after = notebook.cells
        self.assertEqual(before.source, "values = [1, 2, 3]\nlen(values)")
        self.assertEqual(before.outputs[0].data["text/plain"], "3")
        self.assertEqual(
            plot.source,
            "import matplotlib.pyplot as plt\n\n"
            "fig, ax = plt.subplots()\n"
            "for value in values:\n"
            "    ax.plot([0, 1], [0, value])\n"
            "plt.show()",
        )
        self.assertIsNone(plot.execution_count)
        self.assertEqual(plot.outputs, [])
        self.assertEqual(after.source, "sum(values)")
        self.assertEqual(after.outputs[0].data["text/plain"], "6")

    def test_inline_plot_is_flushed_at_end_of_examples(self):
        notebook = examples_to_notebook([".. plot::", "", "    draw()"])
        self.assertEqual([cell.source for cell in notebook.cells], ["draw()"])

    def test_only_supported_inline_python_is_converted(self):
        notebook = examples_to_notebook(
            [
                ".. plot::",
                "",
                ".. plot:: example.py",
                "",
                "    Caption is not Python.",
                "",
                ".. plot::",
                "    :format: doctest",
                "",
                "    >>> draw()",
                "",
                ".. plot::",
                "",
                "    >>> draw()",
            ]
        )
        self.assertEqual(notebook.cells, [])
