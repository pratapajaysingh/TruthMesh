"""Conservative, deterministic correction proposals."""
import re
from decimal import Decimal, InvalidOperation, localcontext


def proposals(report):
    output = []
    for claim in report.claims:
        for test in claim.test_results:
            d = test.details or {}
            if test.test_type == 'numerical' and test.status == 'fail':
                start, end = claim.span_start, claim.span_end
                original = claim.claim_text
                replacement = None
                try:
                    with localcontext() as ctx:
                        ctx.prec = 40
                        n, den, old, new = [Decimal(str(d[k])) for k in ('numerator','denominator','reported','calculated')]
                        matches = list(re.finditer(r'(?<![\w.,+-])\d+(?:\.\d+)?\s*%', original))
                        # Require a single percentage and exact source span.
                        if (all(x.is_finite() for x in (n,den,old,new)) and 0 <= n <= den and den > 0
                            and abs(n / den * 100 - new) <= Decimal('0.00000001')
                            and abs(old-new) > Decimal('0.05') and len(matches)==1
                            and Decimal(matches[0].group().rstrip('%').strip()) == old
                            and start is not None and end is not None and 0 <= start < end <= len(report.content)
                            and report.content[start:end] == original):
                            # Only auto-edit explicit count patterns, not inferred operands.
                            count = re.search(r'\b([\d,]+)\s+(?:[\w-]+\s+){0,5}(?:of whom|of which)\s+([\d,]+)\b', original, re.I)
                            if not count:
                                count = re.search(r'\b([\d,]+)\s+(?:[\w-]+\s+){0,8}found that\s+([\d,]+)\b', original, re.I)
                            direct = re.search(r'\b([\d,]+)\s+out of\s+([\d,]+)\b', original, re.I)
                            grounded = (count and Decimal(count[1].replace(',',''))==den and Decimal(count[2].replace(',',''))==n) or (direct and Decimal(direct[1].replace(',',''))==n and Decimal(direct[2].replace(',',''))==den)
                            if grounded:
                                m=matches[0]
                                replacement=original[:m.start()]+format(new.normalize(),'f')+'%'+original[m.end():]
                except (InvalidOperation, KeyError, TypeError, ValueError, ArithmeticError):
                    pass
                output.append(dict(id=str(test.id), claim_id=str(claim.id), original=original, replacement=replacement, start=start, end=end, reason='Recalculate percentage from explicit counts; review context before approval.', applicable=replacement is not None))
            elif (test.test_type == 'causal' and d.get('unsupported') is True) or (test.test_type == 'citation' and test.status == 'insufficient_evidence') or (test.test_type == 'numerical' and test.status == 'insufficient_evidence'):
                output.append(dict(id=str(test.id), claim_id=str(claim.id), original=claim.claim_text, replacement=None, start=claim.span_start, end=claim.span_end, reason='Manual review required: verify source, statistic or causal reasoning before rewriting.', applicable=False))
    return output


def apply(content, selected):
    boundary=len(content)
    for p in sorted(selected,key=lambda x:x['start'],reverse=True):
        s,e=p['start'],p['end']
        if not p['applicable'] or e>boundary or content[s:e]!=p['original']:
            raise ValueError('Overlapping or stale correction')
        content=content[:s]+p['replacement']+content[e:]
        boundary=s
    return content
