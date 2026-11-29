"""Reconcile normalized link-query rows against independent directed source links.

Optional maintenance/report diagnostic, not a DAX executor or UI test. Callers
normalize real source/query column names to id/source/target without changing IDs.
"""


def check_link_scope(reference_links, observed_rows, selected_sources=None):
    def index(rows, label):
        result = {}
        for row in rows:
            if not isinstance(row, dict) or any(not isinstance(row.get(k), str) or not row[k] for k in ('id', 'source', 'target')):
                raise ValueError(label + ' links need nonempty string id/source/target')
            if row['id'] in result:
                raise ValueError(label + ' contains duplicate link ID: ' + row['id'])
            result[row['id']] = (row['source'], row['target'])
        return result
    reference = index(reference_links, 'Reference')
    observed = index(observed_rows, 'Observed')
    selected = None if selected_sources is None else set(selected_sources)
    expected = {key: endpoints for key, endpoints in reference.items()
                if selected is None or endpoints[0] in selected}
    missing = sorted(set(expected) - set(observed))
    unexpected = sorted(set(observed) - set(expected))
    changed = sorted(key for key in set(expected) & set(observed) if expected[key] != observed[key])
    return {'passed': not (missing or unexpected or changed), 'expected_links': len(expected),
            'observed_links': len(observed), 'expected_connected_nodes': len({n for edge in expected.values() for n in edge}),
            'missing_ids': missing, 'unexpected_ids': unexpected, 'changed_endpoints': changed,
            'limits': 'Independent normalized link identity comparison only; no live Graph rendering, selection or performance claim.'}
