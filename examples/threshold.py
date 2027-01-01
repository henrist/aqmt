#!/usr/bin/env python3
#
# The rate DCTCP achieves on DualPI2 with different marking thresholds
# in the low latency queue.
#

import sys

from aqmt import Testbed, TestEnv, archive_test, run_test, steps
from aqmt.plot import PlotAxis, collection_components, flow_components
from aqmt.plugins import ss_rtt
from aqmt.traffic import greedy


def test(result_folder):

    def set_idle(testdef):
        testbed = testdef.testenv.testbed
        est_window = (testbed.rtt_servera / 1000) * testbed.bitrate / 8 / 1448
        inc_per_sec = 1000 / (testbed.rtt_servera + 2)

        testbed.ta_idle = 1 + est_window / inc_per_sec * 1.5
        yield

    def skip_large_window(testenv):
        limit = 900 * 1448 * 8
        return testenv.testbed.rtt_servera / 1000 * testenv.testbed.bitrate > limit

    def my_test(testcase):
        testcase.traffic(greedy, node='a', tag='DCTCP')

    testbed = Testbed(10*1000, 250)
    testbed.cc('a', 'dctcp', testbed.ECN_INITIATE)

    dualpi2 = 'any_ect target 15ms tupdate 15ms alpha 0.15625 beta 1.5625 coupling_factor 2 min_qlen_step 1 drop_on_overload limit 1000'

    archive_test(__file__, result_folder)

    run_test(
        folder=result_folder,
        title='Testing DCTCP rate on DualPI2',
        testenv=TestEnv(testbed),
        steps=(
            steps.add_pre_hook(ss_rtt.pre_hook),
            steps.html_index(),
            steps.plot_compare(components=[
                collection_components.utilization_queues(),
                collection_components.queueing_delay(keys=False),
                collection_components.window(keys=False),
                collection_components.drops_marks(),
                ss_rtt.plot_comparison_rtt(subtract_base_rtt=True, keys=False),
            ]),
            steps.plot_test(components=[
                flow_components.utilization_queues(),
                flow_components.window(),
                flow_components.queueing_delay(),
                flow_components.drops_marks(),
                ss_rtt.plot_flow_rtt(subtract_base_rtt=True),
            ]),
            steps.branch_sched([
                # tag, title, name, params
                ('dualpi2-1000', '1', 'dualpi2', dualpi2 + ' step_thresh 1ms'),
                ('dualpi2-5000', '5', 'dualpi2', dualpi2 + ' step_thresh 5ms'),
            ], titlelabel='Threshold [ms]'),
            steps.plot_compare(name='small', x_axis=PlotAxis.LINEAR_XTICS, title=False, components=[
                collection_components.utilization_total_only(),
                collection_components.queueing_delay(keys=False),
                collection_components.window(keys=False),
                collection_components.drops_marks(),
                ss_rtt.plot_comparison_rtt(subtract_base_rtt=True, keys=False),
            ], x_scale=0.7, y_scale=0.6),
            steps.branch_bitrate([
                10,
                50,
                100,
                200,
                400,
            ]),
            steps.branch_rtt([
                1,
                2,
                5,
                8,
                10,
                12,
                14,
                15,
                17,
                20,
                25,
                30,
            ]),
            steps.skipif(skip_large_window),
            set_idle,
            my_test,
        )
    )


if __name__ == '__main__':
    test(sys.argv[1] if len(sys.argv) > 1 else 'results/threshold')
