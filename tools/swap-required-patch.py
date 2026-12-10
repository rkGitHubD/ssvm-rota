p = "Index.html"; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80])
    s = s.replace(old, new)

# Helper: does this member already have a pending swap request for this week + role?
sub("""// A card with a header that shows or hides its contents; starts closed.""",
"""const swapPending = (offers, me, slotKey, role) => (offers||[]).some(o => o && o.type === "swap" && o.status === "pending"
  && o.memberId === me && o.slotKey === slotKey && o.role === role);
// A card with a header that shows or hides its contents; starts closed.""")

# Badge: weeks already sent for a swap don't need action from the member
sub("""  }, 0) + myUnagreedWeeks(rotas, allSlots, currentUser.memberId).length : 0;""",
"""  }, 0) + myUnagreedWeeks(rotas, allSlots, currentUser.memberId).filter(w => !swapPending(generalOffers, currentUser.memberId, w.slot.key, w.role)).length : 0;""")

sub("""function AgreeMyWeeks({ rotas, upRotas, allSlots, currentUser, showToast }) {
  const weeks = myUnagreedWeeks(rotas, allSlots, currentUser.memberId);
  if (!weeks.length) return null;
  const agree = list => {""",
"""function AgreeMyWeeks({ rotas, upRotas, allSlots, currentUser, showToast, generalOffers=[], upGeneralOffers }) {
  const [asking, setAsking] = useState("");   // slotKey|role of the week being sent for a swap
  const [note, setNote]     = useState("");
  const me = currentUser.memberId;
  const weeks = myUnagreedWeeks(rotas, allSlots, me);
  if (!weeks.length) return null;
  const isSent = w => swapPending(generalOffers, me, w.slot.key, w.role);
  const open = weeks.filter(w => !isSent(w));
  const askSwap = w => {
    if (!upGeneralOffers) return;
    if (isSent(w)) return showToast("A swap is already requested for that week","error");
    upGeneralOffers([...(generalOffers||[]), { id:uid(), type:"swap", memberId:me, name:currentUser.name, slotKey:w.slot.key, role:w.role,
      withId:"", withSlotKey:"", note:note.trim(), status:"pending", createdAt:new Date().toISOString() }]);
    setAsking(""); setNote("");
    showToast("Swap request sent to the admin");
  };
  const agree = list => {""")

sub("""    <Fold icon="🗓" title="Please confirm your rota weeks" alert={weeks.length}>""",
    """    <Fold icon="🗓" title="Please confirm your rota weeks" alert={open.length} total={open.length ? 0 : weeks.length}>""")

sub("""          <p className="text-xs text-amber-700 mt-0.5">You've been given these weeks. Agree to each one, or ask for a swap below if you can't make it.</p>
        </div>
        {weeks.length > 1 && <button onClick={()=>agree(weeks)} className="text-xs bg-emerald-600 text-white px-3 py-1.5 rounded-lg font-bold whitespace-nowrap">✓ Agree to all</button>}""",
"""          <p className="text-xs text-amber-700 mt-0.5">You've been given these weeks. Agree to each one, or tap 🔁 Swap required if you can't make it — the admin will arrange it.</p>
        </div>
        {open.length > 1 && <button onClick={()=>agree(open)} className="text-xs bg-emerald-600 text-white px-3 py-1.5 rounded-lg font-bold whitespace-nowrap">✓ Agree to all</button>}""")

sub("""        {weeks.map(w => (
          <div key={w.slot.key+w.role} className="flex items-center gap-3 px-3 py-2 text-sm">
            <span className="flex-1">{slotText(w.slot)} <span className="text-xs text-slate-500">as {SWAP_ROLE[w.role]}</span></span>
            <button onClick={()=>agree([w])} className="text-xs bg-emerald-50 border border-emerald-200 text-emerald-700 px-3 py-1 rounded-lg font-semibold">✓ I agree</button>
          </div>
        ))}""",
"""        {weeks.map(w => { const k = w.slot.key + "|" + w.role, sent = isSent(w); return (
          <div key={k} className="px-3 py-2 text-sm">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="flex-1 min-w-[10rem]">{slotText(w.slot)} <span className="text-xs text-slate-500">as {SWAP_ROLE[w.role]}</span></span>
              {sent
                ? <span className="text-xs bg-violet-100 text-violet-700 px-2.5 py-1 rounded-full font-semibold whitespace-nowrap">🔁 Swap requested · with admin</span>
                : <>
                    <button onClick={()=>agree([w])} className="text-xs bg-emerald-50 border border-emerald-200 text-emerald-700 px-3 py-1 rounded-lg font-semibold">✓ I agree</button>
                    {upGeneralOffers && <button onClick={()=>{ setAsking(asking === k ? "" : k); setNote(""); }} className="text-xs bg-violet-50 border border-violet-200 text-violet-700 px-3 py-1 rounded-lg font-semibold">🔁 Swap required</button>}
                  </>}
            </div>
            {asking === k && !sent && (
              <div className="flex gap-2 mt-2">
                <input value={note} onChange={e=>setNote(e.target.value)} placeholder="Reason (optional), e.g. away that weekend" autoFocus
                  onKeyDown={e=>{ if (e.key === "Enter") askSwap(w); }}
                  className="flex-1 min-w-0 border border-slate-200 rounded-lg px-2 py-1.5 text-xs focus:outline-none focus:ring-2 focus:ring-violet-300"/>
                <button onClick={()=>askSwap(w)} className="text-xs bg-violet-600 text-white px-3 py-1.5 rounded-lg font-bold whitespace-nowrap">Send to admin</button>
                <button onClick={()=>setAsking("")} className="text-xs text-slate-500">Cancel</button>
              </div>
            )}
          </div>
        ); })}""")

sub("""      <AgreeMyWeeks rotas={rotas} upRotas={upRotas} allSlots={allSlots} currentUser={currentUser} showToast={showToast}/>""",
    """      <AgreeMyWeeks rotas={rotas} upRotas={upRotas} allSlots={allSlots} currentUser={currentUser} showToast={showToast} generalOffers={generalOffers} upGeneralOffers={upGeneralOffers}/>""")
open(p, "w").write(s); print("ok")
# (follow-up layout tweaks applied directly: date on its own line on phones, reason box wraps; text-base on phones stops iOS zoom)
