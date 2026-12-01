"""Analyze normalized short-form evidence locally; no network or provider mutations."""
import argparse
import csv
import hashlib
import json
import statistics
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

FIELDS = tuple((Path(__file__).resolve().parents[1] / 'assets/videos.csv').read_text(encoding='utf-8').strip().split(','))
NUMBERS = ('views', 'followers', 'saves', 'shares', 'comments', 'baseline_views')
BOOLS = ('intent_match', 'has_real_person', 'is_sponsored', 'is_repost', 'brand_safe')


def iso(value):
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError('Dates must use YYYY-MM-DD')
    return parsed


def parse_rows(path):
    unique = {}
    identity = {}
    duplicates = 0
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError('Missing or duplicate headers')
        missing = set(FIELDS) - set(reader.fieldnames)
        if missing:
            raise ValueError('Missing columns: ' + ', '.join(sorted(missing)))
        for raw in reader:
            try:
                if None in raw or any(raw.get(key) is None for key in FIELDS):
                    raise ValueError('Row does not match header')
                row = {key: raw[key].strip() for key in FIELDS}
                for key in ('platform', 'video_id', 'url', 'creator', 'observed_at'):
                    if not row[key]:
                        raise ValueError(f'{key} is required')
                parsed_url = urlparse(row['url'])
                if parsed_url.scheme != 'https' or not parsed_url.netloc or parsed_url.username:
                    raise ValueError('Video URL must use https without embedded credentials')
                observed = iso(row['observed_at'])
                if row['posted_at'] and iso(row['posted_at']) > observed:
                    raise ValueError('Publication date follows observation')
                for key in NUMBERS:
                    if row[key]:
                        if not row[key].isascii() or not row[key].isdigit():
                            raise ValueError(f'{key} must be a nonnegative integer or blank')
                        row[key] = int(row[key])
                    else:
                        row[key] = None
                for key in BOOLS:
                    value = row[key].lower()
                    if value not in ('true', 'false', ''):
                        raise ValueError(f'{key} must be true, false or blank')
                    row[key] = {'true': True, 'false': False, '': None}[value]
                if row['ai_provenance'] not in ('none', 'synthetic', 'mixed', 'unknown', ''):
                    raise ValueError('Invalid ai_provenance')
                if row['hook_source'] not in ('spoken', 'onscreen', 'unknown', ''):
                    raise ValueError('Invalid hook_source; captions are not video openings')
                key = (row['platform'], row['video_id'])
                current_identity = (row['url'], row['creator'], row['posted_at'])
                if key in identity and identity[key] != current_identity:
                    raise ValueError('Video identity changed between snapshots')
                identity[key] = current_identity
                snapshot = (*key, row['observed_at'])
                if snapshot in unique:
                    if unique[snapshot] != row:
                        raise ValueError('Conflicting duplicate snapshot')
                    duplicates += 1
                else:
                    unique[snapshot] = row
            except ValueError as error:
                raise ValueError(f'CSV line {reader.line_num}: {error}') from error
    return list(unique.values()), duplicates


def per_thousand(numerator, views):
    return numerator * 1000 / views if numerator is not None and views is not None and views > 0 else None


def analyze(path, as_of, max_age_days=30, languages=(), allow_ai=False, include_sponsored=False):
    cutoff = iso(as_of)
    if max_age_days < 0:
        raise ValueError('max_age_days must be nonnegative')
    rows, duplicate_count = parse_rows(path)
    latest = {}
    future = 0
    for row in rows:
        if iso(row['observed_at']) > cutoff:
            future += 1
            continue
        key = (row['platform'], row['video_id'])
        if key not in latest or row['observed_at'] > latest[key]['observed_at']:
            latest[key] = row
    included, excluded = [], []
    for row in latest.values():
        reasons = []
        for key in ('intent_match', 'brand_safe'):
            if row[key] is not True:
                reasons.append(key + ('_unknown' if row[key] is None else '_false'))
        if row['is_repost'] is not False:
            reasons.append('repost_unknown' if row['is_repost'] is None else 'repost')
        if row['is_sponsored'] is None:
            reasons.append('sponsorship_unknown')
        elif row['is_sponsored'] and not include_sponsored:
            reasons.append('sponsored')
        if row['ai_provenance'] in ('', 'unknown'):
            reasons.append('ai_provenance_unknown')
        if not allow_ai:
            if row['has_real_person'] is not True:
                reasons.append('real_person_unknown' if row['has_real_person'] is None else 'no_real_person')
            if row['ai_provenance'] in ('synthetic', 'mixed'):
                reasons.append('synthetic_content')
        if languages and row['language'].lower() not in languages:
            reasons.append('language_out_of_scope_or_unknown')
        age = (cutoff - iso(row['posted_at'])).days if row['posted_at'] else None
        if age is None:
            reasons.append('publication_date_unknown')
        elif age > max_age_days:
            reasons.append('historical')
        if row['views'] is None:
            reasons.append('views_unknown')
        if reasons:
            excluded.append({'platform': row['platform'], 'video_id': row['video_id'], 'url': row['url'], 'reasons': reasons})
            continue
        result = dict(row)
        result['age_days_at_report'] = age
        result['rates_per_1000_views'] = {key: per_thousand(row[key], row['views']) for key in ('saves', 'shares', 'comments')}
        known = all(row[key] is not None for key in ('saves', 'shares', 'comments'))
        result['engagement_complete'] = known
        result['total_interactions_per_1000_views'] = per_thousand(sum(row[key] for key in ('saves', 'shares', 'comments')), row['views']) if known else None
        result['views_to_followers'] = row['views'] / row['followers'] if row['followers'] else None
        result['views_to_baseline'] = row['views'] / row['baseline_views'] if row['baseline_views'] else None
        result['verified_opening'] = row['hook'] if row['hook_source'] in ('spoken', 'onscreen') and row['hook'] else None
        included.append(result)
    groups = defaultdict(list)
    for row in included:
        groups[(row['platform'], row['is_sponsored'])].append(row)
    summaries = []
    for (platform, sponsored), members in sorted(groups.items()):
        values = [row['views'] for row in members]
        formats = defaultdict(list)
        for row in members:
            row['views_percentile_in_sample'] = (sum(v < row['views'] for v in values) + 0.5 * sum(v == row['views'] for v in values)) / len(values)
            if all(row[k] for k in ('content_format', 'filming_style', 'setting')):
                formats[(row['content_format'], row['filming_style'], row['setting'])].append(row)
        repeated = []
        for fmt, examples in sorted(formats.items()):
            creators = sorted({row['creator'] for row in examples})
            if len(creators) >= 2:
                repeated.append({'format': fmt[0], 'filming_style': fmt[1], 'setting': fmt[2], 'creators': creators,
                                 'videos': len(examples), 'median_views': statistics.median(row['views'] for row in examples),
                                 'source_urls': [row['url'] for row in examples], 'status': 'repeated_candidate_not_causal_proof'})
        summaries.append({'platform': platform, 'sponsored': sponsored, 'videos': len(members),
                          'distinct_creators': len({row['creator'] for row in members}), 'median_views': statistics.median(values),
                          'complete_engagement_videos': sum(row['engagement_complete'] for row in members),
                          'quartile_comparison_sample_at_least_8': len(members) >= 8, 'repeated_formats': repeated})
    return {'schema_version': 1, 'as_of': as_of, 'max_age_days': max_age_days, 'languages': list(languages),
            'input_sha256': hashlib.sha256(Path(path).read_bytes()).hexdigest(),
            'identical_duplicates_ignored': duplicate_count, 'future_snapshots_excluded': future,
            'latest_videos_considered': len(latest), 'eligible_videos': sorted(included, key=lambda row: (row['platform'], row['is_sponsored'], row['video_id'])),
            'excluded_videos': excluded, 'groups': summaries,
            'limits': ['Descriptive research sample; no causal explanation or automatic winners.',
                       'Age and metric availability may differ; missing is not zero.',
                       'Provider labels require evidence review; sponsored and organic remain separate.',
                       'Repeated formats and followers ratios are hypotheses, not business outcomes.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--as-of', required=True)
    parser.add_argument('--max-age-days', type=int, default=30)
    parser.add_argument('--languages', default='')
    parser.add_argument('--allow-ai', action='store_true')
    parser.add_argument('--include-sponsored', action='store_true')
    args = parser.parse_args()
    try:
        if args.csv.resolve() == args.output.resolve():
            raise ValueError('Output must differ from input')
        languages = tuple(s.strip().lower() for s in args.languages.split(',') if s.strip())
        report = analyze(args.csv, args.as_of, args.max_age_days, languages, args.allow_ai, args.include_sponsored)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')
        print(json.dumps({'output': str(args.output.resolve()), 'eligible_videos': len(report['eligible_videos']), 'excluded_videos': len(report['excluded_videos'])}))
    except (OSError, ValueError, csv.Error) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
