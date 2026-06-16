import logging
from typing import Dict, Any
import pandas as pd
import json

logger = logging.getLogger(__name__)


def null_checks(df: pd.DataFrame) -> Dict[str, float]:
    pct = (df.isna().mean() * 100).round(2).to_dict()
    logger.info('Null percent computed')
    return pct


def duplicate_checks(df: pd.DataFrame, subset=None) -> Dict[str, Any]:
    total = len(df)
    dup_count = int(df.duplicated(subset=subset).sum())
    logger.info('Duplicate check: %d duplicates found', dup_count)
    return {'total_rows': total, 'duplicates': dup_count}


def schema_check(df: pd.DataFrame, expected_schema: Dict[str, str]) -> Dict[str, Any]:
    issues = {'missing_columns': [], 'type_mismatches': {}}
    for col, exp_type in expected_schema.items():
        if col not in df.columns:
            issues['missing_columns'].append(col)
        else:
            actual_dtype = str(df[col].dtype)
            if exp_type not in actual_dtype:
                issues['type_mismatches'][col] = {'expected': exp_type, 'actual': actual_dtype}
    logger.info('Schema check completed with %d missing columns', len(issues['missing_columns']))
    return issues


def range_check(df: pd.DataFrame, column: str, min_value=None, max_value=None) -> Dict[str, Any]:
    series = df[column]
    issues = {}
    if min_value is not None:
        low = series < min_value
        issues['below_min'] = int(low.sum())
    if max_value is not None:
        high = series > max_value
        issues['above_max'] = int(high.sum())
    logger.info('Range check for %s completed', column)
    return issues


def business_rule_check(df: pd.DataFrame) -> Dict[str, Any]:
    # Example: movies should have duration_unit 'min'
    res = {}
    if 'type' in df.columns and 'duration_unit' in df.columns:
        mismatch = df[(df['type'].str.lower()=='movie') & (df['duration_unit'].isna() | (~df['duration_unit'].str.contains('min', na=False)))]
        res['movie_duration_mismatch'] = int(len(mismatch))
    logger.info('Business rule checks completed')
    return res


def generate_report(reports: Dict[str, Any], path: str = 'docs/samples/validation_report.json') -> None:
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(reports, f, indent=2)
    logger.info('Validation report written to %s', path)


if __name__ == '__main__':
    # Simple smoke test
    df = pd.DataFrame({'a':[1, None, 3], 'b':[1,1,1]})
    r = {}
    r['nulls'] = null_checks(df)
    r['dups'] = duplicate_checks(df)
    print(r)
