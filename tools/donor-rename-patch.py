# Editing a sponsorship's donor name also corrects the donor list: the old
# spelling is dropped once no sponsorship uses it.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
old = '''    const dk = donorKey(rec.donor), have = donors.find(d => donorKey(d.name) === dk);
    const det = { contact: rec.contact, email: rec.email, gothram: rec.gothram, nakshatram: rec.nakshatram };
    if (!have) upDonors([...donors, { id: uid(), name: rec.donor.trim(), ...Object.fromEntries(Object.entries(det).filter(([, v]) => v)) }].sort((x, y) => x.name.localeCompare(y.name)));
    else if (Object.entries(det).some(([k, v]) => v && !have[k])) upDonors(donors.map(d => d === have ? { ...d, ...Object.fromEntries(Object.entries(det).filter(([k, v]) => v && !d[k])) } : d));'''
new = '''    const dk = donorKey(rec.donor);
    const was = rec.id ? items.flatMap(a => a.donations || []).find(d => d.id === rec.id) : null;
    let nd = donors;
    if (was && donorKey(was.donor) && donorKey(was.donor) !== dk
        && !list.some(a => (a.donations || []).some(d => donorKey(d.donor) === donorKey(was.donor))))
      nd = nd.filter(d => donorKey(d.name) !== donorKey(was.donor));          // old spelling no longer used
    const have = nd.find(d => donorKey(d.name) === dk);
    const det = { contact: rec.contact, email: rec.email, gothram: rec.gothram, nakshatram: rec.nakshatram };
    if (!have) nd = [...nd, { id: uid(), name: rec.donor.trim(), ...Object.fromEntries(Object.entries(det).filter(([, v]) => v)) }].sort((x, y) => x.name.localeCompare(y.name));
    else if (Object.entries(det).some(([k, v]) => v && !have[k])) nd = nd.map(d => d === have ? { ...d, ...Object.fromEntries(Object.entries(det).filter(([k, v]) => v && !d[k])) } : d);
    if (nd !== donors) upDonors(nd);'''
assert s.count(old) == 1
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
