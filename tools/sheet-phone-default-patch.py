# Rota Sheet on phones:
# - The phone view is always what opens first: "Full form" lasts only until the
#   admin goes back to the sheet list, and a phone turned sideways still counts
#   as a phone (touch screen with little height).
# - In the full form, when stacked: Archana, Donations, Expenses, Denomination
#   count, Reconciliation (was: Archana, Denomination, Donations/Expenses, Reconciliation).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new):
    global s
    assert s.count(old) == 1, "not found once: " + old[:90]
    s = s.replace(old, new)

sub('''  const backToList = () => { setView("list"); setEditId(null); };''',
    '''  const backToList = () => { setView("list"); setEditId(null); setAdminFullForm(false); };''')
sub('''// True on phone-sized screens (narrower than Tailwind's md breakpoint)
function useIsPhone() {
  const query = "(max-width: 767px)";''',
'''// True on phone-sized screens (narrower than Tailwind's md breakpoint), and on a phone turned sideways
function useIsPhone() {
  const query = "(max-width: 767px), (pointer: coarse) and (max-height: 500px)";''')

# Full form stacked order: donations/expenses before denominations
sub('''            <div className="w-full lg:w-52 flex-shrink-0 flex flex-col rounded-xl border border-slate-200 overflow-hidden order-2 lg:order-none">''',
    '''            <div className="w-full lg:w-52 flex-shrink-0 flex flex-col rounded-xl border border-slate-200 overflow-hidden order-3 lg:order-none">''')
sub('''              <div className="grid md:grid-cols-2 gap-4 lg:mt-4 mb-3 lg:mb-6 items-stretch order-3 lg:order-none">''',
    '''              <div className="grid md:grid-cols-2 gap-4 lg:mt-4 lg:mb-6 items-stretch order-2 lg:order-none">''')
sub('''          {/* ── Main table + Denomination side-by-side; when stacked, Donations/Expenses come before Reconciliation ── */}''',
    '''          {/* ── Main table + Denomination side-by-side; when stacked: Archana, Donations/Expenses, Denomination, Reconciliation ── */}''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
