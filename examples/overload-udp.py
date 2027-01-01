#!/usr/bin/env python3
#
# Overload using only UDP traffic.
#

import sys
import time

from aqmt import MBIT, Testbed, TestEnv, archive_test, run_test, steps
from aqmt.plot import flow_components
from aqmt.plugins import tc
from aqmt.traffic import udp


def test(result_folder):
    def my_test(testcase):
        testdef = testcase.testenv.testdef

        # split UDP rate in multiple connections
        # to avoid high rates being limited
        udp_rate = testdef.udp_rate
        to_kill = []
        while udp_rate > 0:
            this_rate = min(200, udp_rate)
            udp_rate -= this_rate
            to_kill.append(testcase.traffic(
                udp,
                node=testdef.udp_node,
                bitrate=this_rate * MBIT,
                ect=testdef.udp_ect,
                tag=testdef.udp_tag,
            ))

        time.sleep(30)
        for flow in to_kill:
            flow()

    testbed = Testbed(40*1000, 250, idle=0)
    testbed.rtt(0)  # doesn't really matter for UDP-only test

    level_order = [
        1,  # bitrate
        0,  # scheduler
        2,  # udp rate
        3,  # udp queue
    ]

    dualpi2 = 'any_ect target 15ms tupdate 15ms alpha 0.15625 beta 1.5625 coupling_factor 2 min_qlen_step 1 drop_on_overload'
    pie = 'ecn target 15ms tupdate 15ms alpha 1 beta 10'

    archive_test(__file__, result_folder)

    run_test(
        folder=result_folder,
        title='Overload testing with only UDP',
        testenv=TestEnv(testbed),
        steps=(
            steps.add_pre_hook(tc.pre_hook),
            steps.html_index(level_order=level_order),
            steps.plot_test(components=[
                flow_components.utilization_queues(),
                flow_components.rate_per_flow(),
                flow_components.queueing_delay(),
                flow_components.drops_marks(),
                tc.plot_flow_prob(),
                tc.plot_flow_backlog_pkts(),
            ]),
            steps.branch_sched([
                # tag, title, name, params
                ('dualpi2-1000', 'dualpi2 1000p', 'dualpi2', dualpi2 + ' limit 1000'),
                ('pie-1000', 'PIE 1000p', 'pie', pie + ' limit 1000'),
                ('dualpi2-10000', 'dualpi2 10000p', 'dualpi2', dualpi2 + ' limit 10000'),
                ('pie-10000', 'PIE 10000p', 'pie', pie + ' limit 10000'),
            ]),
            steps.branch_bitrate([
                100,
                300,
                500,
            ]),
            steps.branch_define_udp_rate([
                100,
                200,
                400,
                800,
            ]),
            steps.branch_udp_ect([
                # node, flag, title, traffic tag
                ['a', 'nonect', 'Non-ECT', 'UDP=Non ECT'],
                ['b', 'ect1', 'ECT(1)', 'UDP=ECT(1)'],
            ]),
            my_test,
        )
    )


if __name__ == '__main__':
    test(sys.argv[1] if len(sys.argv) > 1 else 'results/overload-udp')
