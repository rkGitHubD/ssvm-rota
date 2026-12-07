# Sponsorships screen: the "Donors and Sankalpam details" section is removed (Temple Admin → Donors has them).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
o = """      <DonorBook donors={donors} upDonors={upDonors} sponsorships={sponsorships} upSponsorships={upSponsorships} showToast={showToast}/>\n"""
assert s.count(o) == 1; open(p, "w").write(s.replace(o, ""))
