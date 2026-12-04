# Rota Sheet full form: on phones and tablets (below lg) the Donations and
# Expenses cards come before Reconciliation. Order when stacked: registers,
# denominations, donations + expenses, reconciliation. Laptop layout unchanged.
# The main row becomes display:contents below lg so its cards and the
# donations block share one column that CSS order can arrange.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new):
    global s
    assert s.count(old) == 1, "not found once: " + old[:90]
    s = s.replace(old, new)

sub('''          {/* ── Main table + Denomination side-by-side ── */}
          <div className="flex flex-col lg:flex-row gap-3 items-stretch">

            {/* LEFT: Register card — Type, Next No., Count, Pay, Amount */}
            <p className="md:hidden -mb-1 text-xs text-slate-400">Swipe the table sideways for count, pay and amount →</p>
            <div className="flex-1 min-w-0 rounded-xl border border-slate-200 overflow-x-auto">''',
'''          {/* ── Main table + Denomination side-by-side; when stacked, Donations/Expenses come before Reconciliation ── */}
          <div className="flex flex-col gap-3 lg:block">
          <div className="contents lg:flex lg:flex-row lg:gap-3 lg:items-stretch">

            {/* LEFT: Register card — Type, Next No., Count, Pay, Amount */}
            <p className="md:hidden -mb-1 text-xs text-slate-400 order-1 lg:order-none">Swipe the table sideways for count, pay and amount →</p>
            <div className="flex-1 min-w-0 rounded-xl border border-slate-200 overflow-x-auto order-1 lg:order-none">''')
sub('''            {/* MIDDLE: Denomination card */}
            <div className="w-full lg:w-52 flex-shrink-0 flex flex-col rounded-xl border border-slate-200 overflow-hidden">''',
'''            {/* MIDDLE: Denomination card */}
            <div className="w-full lg:w-52 flex-shrink-0 flex flex-col rounded-xl border border-slate-200 overflow-hidden order-2 lg:order-none">''')
sub('''                <div className="w-full lg:w-48 flex-shrink-0 flex flex-col rounded-xl border border-slate-200 overflow-hidden text-xs">''',
'''                <div className="w-full lg:w-48 flex-shrink-0 flex flex-col rounded-xl border border-slate-200 overflow-hidden text-xs order-4 lg:order-none">''')
sub('''              <div className="grid md:grid-cols-2 gap-4 mt-4 mb-6 items-stretch">
                <SheetRegCard isClosed={isClosed}
                  label="Donations" icon="📖" color="emerald"''',
'''              <div className="grid md:grid-cols-2 gap-4 lg:mt-4 mb-3 lg:mb-6 items-stretch order-3 lg:order-none">
                <SheetRegCard isClosed={isClosed}
                  label="Donations" icon="📖" color="emerald"''')
# close the new wrapper after the donations block
sub('''                  sig={ev.orderSig} onSig={v=>up({expenseVouchers:{...ev,orderSig:v}})}/>
              </div>
            );
          })()}

          {/* ── Bottom strip: 3 aligned columns ── */}''',
'''                  sig={ev.orderSig} onSig={v=>up({expenseVouchers:{...ev,orderSig:v}})}/>
              </div>
            );
          })()}
          </div>

          {/* ── Bottom strip: 3 aligned columns ── */}''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
