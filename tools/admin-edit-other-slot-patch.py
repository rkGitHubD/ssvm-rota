#!/usr/bin/env python3
"""Rota Calendar: an admin pressing "Edit this slot" on another person's day clears their own-name
filter, so the slot is in the list and can be edited (1.6 started admins on their own name)."""
import pathlib, sys
P = pathlib.Path(__file__).resolve().parent.parent / "Index.html"
s = P.read_text()
old = '''                <button onClick={()=>setView("list")}
                  className="w-full text-xs bg-indigo-600 text-white rounded-lg py-2 font-semibold hover:bg-indigo-700 transition-colors mt-1">
                  {isAdmin?"Edit this slot →":"View details →"}'''
new = '''                <button onClick={()=>{
                    if (isAdmin && personFilter && !(rota.lead===personFilter || (rota.primary||[]).includes(personFilter) || (rota.secondary||[]).includes(personFilter))) {
                      setPersonFilter(""); setFilter(new Date(slot.date) >= today ? "upcoming" : "all");
                    }
                    setView("list");
                  }}
                  className="w-full text-xs bg-indigo-600 text-white rounded-lg py-2 font-semibold hover:bg-indigo-700 transition-colors mt-1">
                  {isAdmin?"Edit this slot →":"View details →"}'''
if s.count(old) != 1: sys.exit("match count %d" % s.count(old))
P.write_text(s.replace(old, new))
print("admin edit-other-slot patch applied")
