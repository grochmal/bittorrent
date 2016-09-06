# penetration testing part

* Start with black box (testing) approach, argue that metasploit is a tool
  often used for this purpose.

* Penetration testing as a black box technique.

* Talk about metasploit: it is a commercial product, it is ever evolving and
  released almost daily.

NEW:
* Cite the documentation available about metasploit.  Which pieces of the
  documentation might be most useful.

* Talk a little more about the fact that metasploit uses existing exploits.

* Switch to python tools, argue about the fact they're alternatives to
  metasploit.

* Why people prefer python tools to metasploit sometimes?

# fuzzing part

* Argue that fuzzing is easy with python tools (god, how i'm gonna find a
  reference for this, it does make sense but it is hard to argue).

* Fuzzing is a grey box technique.

NEW:
* Talk about the python+pentesting documentation available.

# whitebox part

* Follow from grey box into white box.  Add the fact that closed source
  BitTorrent clients are the most popular (which turns to be a problem for
  white box).

* Therefore we go into disassembly.  First issue is that BitTorrent clients are
  written in a plethora of different languages.

* IDA Pro and jackstab references.

* I guess something more substantial can be said about jackstab: it follows
  function pointers which might be useful for clients in languages as Java or
  Python.  (although the most used client is in C++, therefore we get normal
  function calls anyway.)

* trailofbits.com did not prove useful, another similar lab is
  invisiblethingslab.com .  trailofbits switched to iPhone security
  (seriously?!) and invisible things is only doing rootkits now.  No much point
  in including them i guess

# concurrency part

* Note that disassemblers cannot deal with concurrency.

* Argue that BitTorrent is concurrent by design (there's a lot about it already
  in the report), therefore interesting on this front.

