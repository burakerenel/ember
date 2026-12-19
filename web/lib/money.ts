/** Dollars. Small amounts need more digits: one Haiku question costs a fraction of a cent. */
export function usd(x: number): string {
  return "$" + new Intl.NumberFormat("tr-TR", x > 0 && x < 1 ? { maximumSignificantDigits: 3 }
    : { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(x);
}
