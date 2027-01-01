"""
This plugin samples the probability and backlog that the scheduler
itself reports through `tc`.

PIE reports the probability of dropping or marking a packet. DualPI2 reports
it before it is squared for the classic queue.
"""

import os

import numpy as np
from plumbum.cmd import bash

from aqmt import processes
from aqmt.plot import collectionutil, treeutil
from aqmt.plot.common import add_plot, add_scale


def pre_hook(testcase):
    """
    Field output in tc.log: time in ms, probability in percent, packets in backlog
    """
    cmd = bash['-c', """
        start=$(($(date +%%s%%N)/1000000))
        while true; do
            echo "$(($(date +%%s%%N)/1000000 - start)) $(tc -s qdisc show dev %s | awk '
                /^qdisc/ { found = ($3 == "15:") }
                found && $1 == "backlog" { backlog = $3 }
                found && $1 == "prob" { prob = $2 * 100 }
                END { print prob + 0, backlog + 0 }')"
            sleep .1
        done >'%s'
        """ % (os.environ['IFACE_CLIENTS'], testcase.test_folder + '/tc.log')]
    pid = testcase.testenv.run(cmd, bg=True)
    processes.add_known_pid(pid)


def _plot_flow(ylabel, column, initial_delay, y_logarithmic):
    def plot(testfolder, plotdef):
        label_y_pos = -0.06 * (1/plotdef.y_scale)
        gpi = """
            set format y "%g"
            set format x "%g s"
            set ylabel '""" + ylabel + """'
            """ + add_scale(y_logarithmic) + """
            set xrange [""" + str(-initial_delay) + """:*]
            set label "Time:" at graph -0.01, graph """ + str(label_y_pos) + """ font 'Times-Roman,11pt' tc rgb 'black' right

            plot '""" + testfolder + """/tc.log' using ($1/1000-""" + str(initial_delay) + """):""" + str(column) + """ with lines lw 1.5 notitle

            set format y "%h"
            """
        return {
            'gpi': gpi,
            'skip_sample_line': True,
        }
    return plot


def plot_flow_prob(initial_delay=0, y_logarithmic=False):
    return _plot_flow('Probability in tc [%]', 2, initial_delay, y_logarithmic)


def plot_flow_backlog_pkts(initial_delay=0, y_logarithmic=False):
    return _plot_flow('Backlog [packets]', 3, initial_delay, y_logarithmic)


def _plot_comparison(ylabel, column, y_logarithmic):
    def plot(tree, plotdef, leaf_hook):
        gpi = """
            set ylabel \"""" + ylabel + """\\n{/Times:Italic=10 (p_1, mean, p_{99})}"
            """ + add_scale(y_logarithmic)
        plot_gpi = " 1 lc rgb '#FFFF0000' notitle, \\\n"

        def get_stats(testcase_folder):
            values = np.loadtxt(testcase_folder + '/tc.log', usecols=column - 1)
            values = values[len(values) // 2:]  # same as the other plugins
            return '%f %f %f' % (values.mean(), *np.percentile(values, [1, 99]))

        def leaf(subtree, is_first_set, x):
            nonlocal gpi, plot_gpi
            leaf_hook(subtree, is_first_set, x)

            data = '$data_tc%d_%s' % (column, x)
            gpi += """
                """ + data + """ << EOD
                """ + collectionutil.merge_testcase_data(subtree, get_stats, plotdef.x_axis) + """
                EOD
                """
            xpos = '($1+%s)' % x
            xtic = '' if plotdef.custom_xtics else ':xtic(2)'
            plot_gpi += """\\
                """ + data + """ using """ + xpos + """:3:4:5""" + xtic + """ with yerrorbars pt 2 ps 0.6 lw 1.5 lc 1 notitle, \\
                '' using """ + xpos + """:3 with lines lc rgb 'gray' notitle, \\
                """

        treeutil.walk_leaf(tree, leaf)
        gpi += """
            plot \\
            """ + add_plot(plot_gpi)

        return {
            'y_logarithmic': y_logarithmic,
            'gpi': gpi,
            'key_rows': 0,
        }
    return plot


def plot_comparison_prob(y_logarithmic=False):
    return _plot_comparison('Probability in tc [%]', 2, y_logarithmic)


def plot_comparison_backlog_pkts(y_logarithmic=False):
    return _plot_comparison('Backlog [packets]', 3, y_logarithmic)
