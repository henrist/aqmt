#!/usr/bin/env python3
#
# UDP overload together with TCP traffic.
#

import math
import sys
import time

from aqmt import MBIT, Testbed, TestEnv, archive_test, run_test, steps
from aqmt.plot import PlotAxis, collection_components, flow_components
from aqmt.plugins import dstat, ss_rtt, tc
from aqmt.traffic import greedy, udp


def test(result_folder):

    def custom_cc(testdef):
        testdef.testbed.cc('a', 'cubic', testbed.ECN_ALLOW)
        testdef.flows_a_tag = 'CUBIC (no ECN)'
        if testdef.testbed.aqm_name == 'dualpi2':
            testdef.testbed.cc('b', 'dctcp', testbed.ECN_INITIATE)
            testdef.flows_b_tag = 'DCTCP (ECN)'
        else:
            testdef.testbed.cc('b', 'cubic', testbed.ECN_INITIATE)
            testdef.flows_b_tag = 'ECN-CUBIC'

        # no yield value as we don't cause a new branch
        yield

    def branch_flow_set(flow_list):
        def branch(testdef):
            for flows_a_num, flows_b_num in flow_list:
                testdef.flows_a_num = flows_a_num
                testdef.flows_b_num = flows_b_num
                yield {
                    'tag': 'flow-%d-%d' % (flows_a_num, flows_b_num),
                    'title': '%d Non-ECN vs %d ECN' % (flows_a_num, flows_b_num),
                    'titlelabel': 'Flow combination',
                }
        return branch

    def my_test(testcase):
        testdef = testcase.testenv.testdef

        for x in range(testdef.flows_a_num):
            testcase.traffic(greedy, node='a', tag=testdef.flows_a_tag)

        for x in range(testdef.flows_b_num):
            testcase.traffic(greedy, node='b', tag=testdef.flows_b_tag)

        time.sleep(1)
        testcase.traffic(
            udp,
            node=testdef.udp_node,
            bitrate=testdef.udp_rate * MBIT,
            ect=testdef.udp_ect,
            tag=testdef.udp_tag,
        )

    testbed = Testbed()
    testbed.bitrate = 100 * MBIT

    t = 20
    testbed.ta_delay = 250
    testbed.ta_samples = math.ceil(t / (testbed.ta_delay/1000))

    level_order = [
        3,  # udp queue
        0,  # rtt
        2,  # flow combination
        1,  # sched
        4,  # udp rate
    ]

    archive_test(__file__, result_folder)

    def plot_udp_queue(name, udp_queue):
        """Two smaller plots for one kind of UDP traffic"""
        args = {
            'title': False,
            'subtitle': False,
            'level_order': level_order,
            'x_axis': PlotAxis.LOGARITHMIC,
            'skip_levels': [udp_queue, 0],
            'lines_at_x_offset': [100],
            'x_scale': 0.7,
        }
        return (
            steps.plot_compare(name=name + '-a', y_scale=1, components=[
                collection_components.utilization_tags(),
                collection_components.queueing_delay(range_to='40'),
                collection_components.drops_marks(),
            ], **args),
            steps.plot_compare(name=name + '-b', y_scale=0.7, components=[
                collection_components.utilization_tags(y_logarithmic=True, range_from_log='0.01', range_to_log='10'),
                ss_rtt.plot_comparison_rtt(subtract_base_rtt=True, keys=False),
                tc.plot_comparison_prob(),
                tc.plot_comparison_backlog_pkts(),
            ], **args),
        )

    run_test(
        folder=result_folder,
        title='Overload in mixed traffic',
        subtitle='Testrate: 100 Mb/s - D = DCTCP, C = CUBIC, EC = ECN-CUBIC',
        testenv=TestEnv(testbed),
        steps=(
            steps.add_pre_hook(tc.pre_hook),
            steps.add_pre_hook(dstat.pre_hook),
            steps.add_pre_hook(ss_rtt.pre_hook),
            steps.add_pre_hook(lambda testcase: time.sleep(2)),
            steps.html_index(level_order=level_order),
            steps.plot_compare(level_order=level_order, x_axis=PlotAxis.LOGARITHMIC, components=[
                collection_components.utilization_tags(),
                collection_components.queueing_delay(),
                collection_components.drops_marks(),
                dstat.plot_comparison_cpu(),
                dstat.plot_comparison_int_csw(),
                ss_rtt.plot_comparison_rtt(),
                tc.plot_comparison_prob(),
                tc.plot_comparison_backlog_pkts(),
            ], lines_at_x_offset=[100], x_scale=3),
            *plot_udp_queue('nonect', 0),
            *plot_udp_queue('ect1', 1),
            steps.plot_test(components=[
                flow_components.utilization_queues(),
                flow_components.rate_per_flow(),
                flow_components.rate_per_flow(y_logarithmic=True),
                flow_components.queueing_delay(),
                flow_components.queueing_delay(y_logarithmic=True),
                flow_components.drops_marks(),
                flow_components.drops_marks(y_logarithmic=True),
                dstat.plot_flow_cpu(),
                dstat.plot_flow_int_csw(),
                ss_rtt.plot_flow_rtt(initial_delay=2),
                tc.plot_flow_prob(initial_delay=2),
                tc.plot_flow_backlog_pkts(initial_delay=2),
            ]),
            steps.branch_rtt([
                10,
            ]),
            steps.branch_sched([
                # tag, title, name, params
                ('dualpi2', 'DualPI2', 'dualpi2',
                    'any_ect target 15ms tupdate 15ms alpha 0.15625 beta 1.5625 coupling_factor 2 min_qlen_step 1 drop_on_overload limit 1000'),
                ('pie', 'PIE', 'pie', 'ecn target 15ms tupdate 15ms alpha 1 beta 10 limit 1000'),
            ]),
            custom_cc,
            branch_flow_set([
                # num normal in a, num normal in b
                [0, 1],
                [1, 0],
                [5, 5],
            ]),
            steps.branch_udp_ect([
                # node, flag, title, traffic tag
                ['a', 'nonect', 'Non-ECT', 'UDP=Non ECT'],
                ['b', 'ect1', 'ECT(1)', 'UDP=ECT(1)'],
            ]),
            steps.branch_define_udp_rate(
                [70, 80, 90, 93, 95, 96, 97, 97.5, 98, 98.5, 99, 99.5, 100, 100.5]
                + list(range(101, 126))
                + [128, 130, 135, 140, 150, 160, 180, 200],
                title='%g'),
            my_test,
        ),
    )


if __name__ == '__main__':
    test(sys.argv[1] if len(sys.argv) > 1 else 'results/overload-mixed')
