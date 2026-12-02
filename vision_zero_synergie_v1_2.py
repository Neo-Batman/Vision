# VISION - Open Source Project
# Copyright 2026 Neo
# SPDX-License-Identifier: Apache-2.0
#
# Licensed under the Apache License, Version 2.0.
# https://www.apache.org/licenses/LICENSE-2.0

"""taktical Vision – Zero Signal Core, V0.2 (JSON codec and analyser)."""
import math
import json
import uuid
from time import perf_counter_ns
from datetime import datetime, timezone

class ZeroSignalCore:
    def __init__(self, tolerance=0.001):
        self.tolerance = tolerance
        self.history = []

    def find_zero(self, data, path='$', stats=None):
        if stats is None:
            stats = {'visited': 0}
        stats['visited'] += 1
        results = []
        if isinstance(data, dict):
            for key, value in data.items():
                results.extend(self.find_zero(value, f'{path}.{key}', stats))
        elif isinstance(data, (list, tuple)):
            for index, value in enumerate(data):
                results.extend(self.find_zero(value, f'{path}[{index}]', stats))
        elif isinstance(data, (int, float)) and not isinstance(data, bool) and data == 0:
            results.append({'path': path, 'value': data, 'type': 'ZERO_FOUND', 'visit_step': stats['visited']})
        return results

    def mouse_signal(self, x, y, origin_x=0, origin_y=0):
        signal = (float(x-origin_x), float(y-origin_y))
        if not all(map(math.isfinite, signal)):
            raise ValueError('Coordinates must be finite')
        return signal

    def reverse_signal(self, signal):
        return tuple(-v for v in signal)

    def crosspoint(self, signal, reverse):
        return tuple((a+b)/2 for a,b in zip(signal, reverse))

    def data_pull(self, signal):
        return 1/(1+math.hypot(*signal))

    def dual_click_signal(self, distance, width):
        if not all(map(math.isfinite, (distance, width))) or distance <= 0 or width <= 0:
            raise ValueError('Positive finite geometry required')
        angle = math.atan2(width / 2, distance)
        cross_distance = width / (2 * math.tan(angle))
        length = math.hypot(width / 2, cross_distance)
        return {
            'CLICK': 1,
            'LEFT': {'origin': (-width/2, 0), 'angle': math.degrees(angle), 'length': length},
            'RIGHT': {'origin': (width/2, 0), 'angle': -math.degrees(angle), 'length': length},
            'CROSSPOINT': (0, cross_distance), 'ZERO': 0,
            'DISTANCE': cross_distance, 'DATA_PULL': 1/(1+cross_distance),
            'RETURN': 2*length, 'TYPE': 'DERIVED_DATA',
            'distance_unit': 'MODEL_UNIT'
        }

    def request_zero(self, x, y, data=None, model_distance=100, width=60):
        started = perf_counter_ns()
        signal = self.mouse_signal(x,y)
        reverse = self.reverse_signal(signal)
        distance = math.hypot(*signal)
        geometry = self.dual_click_signal(model_distance, width)
        stats = {'visited': 0}
        search_start = perf_counter_ns()
        matches = self.find_zero(data, stats=stats)
        search_ns = perf_counter_ns() - search_start
        response = dict(format='VISION-ZSC/0.2', id=str(uuid.uuid4()),
            timestamp=datetime.now(timezone.utc).isoformat(), input_signal=signal,
            reverse_signal=reverse, crosspoint=self.crosspoint(signal,reverse),
            zero_distance=distance, data_pull=self.data_pull(signal),
            zero_matches=matches, zero_count=len(matches),
            within_tolerance=distance<=self.tolerance,
            signal_origin='LOCAL_COMPUTATION', classification='DERIVED_DATA')
        response.update(dual_signal=geometry, search_steps=stats['visited'], search_ns=search_ns, processing_ns=perf_counter_ns()-started)
        self.history.append(response)
        return response

    @staticmethod
    def encode(response):
        return json.dumps(response, indent=4, allow_nan=False)

    @staticmethod
    def decode(payload):
        response = json.loads(payload)
        if not isinstance(response, dict) or response.get('format') not in ('VISION-ZSC/0.1', 'VISION-ZSC/0.2'):
            raise ValueError('Unsupported ZSC format')
        return response

    def export(self):
        return self.encode(self.history)

if __name__ == '__main__':
    vision = ZeroSignalCore()
    response = vision.request_zero(60,40, {'channel_A':[12,0,8,4], 'channel_B':[0,7,0,3], 'reference':0})
    assert response['zero_count'] == 4
    assert response['crosspoint'] == (0,0)
    assert vision.decode(vision.encode(response))['zero_count'] == 4
    assert not vision.find_zero(False)
    g = response['dual_signal']
    assert math.isclose(g['DISTANCE'], 100)
    assert math.isclose(g['LEFT']['angle'], -g['RIGHT']['angle'])
    assert math.isclose(g['RETURN'], 2*math.hypot(30,100))
    assert response['search_steps'] == 12
    assert response['processing_ns'] >= response['search_ns'] >= 0
    print(vision.encode(response))