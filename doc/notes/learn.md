# Methodology draft

(this 1st paragraph is just an introduction to this text, it will not go into
the report)

The main objective of the PhD was to specialise into the area of security, and,
moreover, specialise into well defined areas within the area of security.  The
original thought for the project was to learn (specialise in) the process of
finding and proving security relevant bugs in software connected to the
network.  That is a big enough area in itself, therefore subareas of it needed
to be selected.  The subareas decided were: to build a very good knowledge of
*penetration testing*, good understanding of *assembler level debugging* and
some knowledge on network congestion.  Intermingling these three areas is
BitTorrent, which has [weak security prospects][btsp] in the BitTorrent clients
and [several issues with *network congestion*][btnc].

[btsp]: "" "i can find a referece for this"
[btnc]: "" "i can find a referece for this"

**Penetration testing** is an area more complex than just finding bugs at
random, it tries automate the discovery of security relevant bugs by scripting
together known vulnerabilities.  One can find bugs by randomly probing a
system, but an automated way of probing the system will often prove as much
effective.  Today the most advanced tool for automating probing scripts for
penetration testing is [metasploit][mtsp].  Metasploit is a big collection of
known vulnerabilities paired with a scripting engine, which can combine
different exploit runs and can automate the run of several exploits in
sequence.  Metasploit is updated with new exploits and released almost daily,
therefore understanding of metasploit will provide us with a good understanding
where penetration testing stands today.

michael:
* talk that metasploit is a balck box approach
* talk a little more about the fact that metasploit uses existing exploits
* read black hat python, argue about the python alternatives to metasploit

We reviewed the text evolved from the previous meeting and agreed on extending
the first two parts of it in the following way:

* talk about metasploit as a black box
* argue alternatives to metasploit
* approach grey box analysis with fuzzing
* follow into disassembly
* check disassembly analysis tools
* add concurrency to the analysis to link it to bittorrent.

[mtsp]: "" "i can find a referece for this"

On the other hand, **metasploit** is also a reporting tool.  In the industry,
the final report from a penetration test is the most important outcome of it.
The metasploit engine stores the logs off all tests performed during the
penetration test and can perform searches and aggregation on this log data.
For the purposes of studying a single program the reporting engine is not
attractive, but for a distributed system akin of BitTorrent the metasploit
reporting engine might be a useful tool to understand what happens in the
network.

Metasploit is well documented and has a large community: several books, main
program documentation and documentation of every script and shellcode.  A good
deal of reading will need to be put into understanding it but there is no lack
of material to read.

Code auditing and debugging are other ways of discovering security critical
bugs.  BitTorrent clients are written in a plethora of different programming
languages and several of them are closed source, therefore code auditing might
prove to be hard.  Debugging would also be problematic with clients written in
different programming languages.  An approach closer to penetration testing
would be needed.  **Debugging at assembly level** is one such option: security
critical bugs happen most often at system calls and system calls can be
recognised at assembly level.

My understanding of **assembly** level debugging is decent, but limited by a
not very good understanding of assembly itself.  Assembly presents patterns
that can be identified and parts of them analysed, disassemblers work in this
way: by finding these patterns and displaying them as a net of patterns similar
to the original function calls in the code of the program.  Yet, BitTorrent
clients might prove to be a big challenge for this approach, since all
BitTorrent clients are heavily multi-threaded programs.  Debugging
multi-threaded programs is a hard problem, moreover at assembly level.
Assembly patterns and disassembly is documented and can be understood to a good
level from that documentation alone.

(add a reference to IDA pro maybe?)

(In the paragraph above i try to say that i can run GDB and figure out what
function calls go where from the assembly.  I can figure out what is where on
the stack.  But i do not really understand how the stack is built the way it is
built, a piece of knowledge that i believe would make things a little easier.)

BitTorrent is a distributed system, several works deal with issues of
distributed systems and use  BitTorrent as an example.  Yet, one interesting
BitTorrent feature that is not present in most distributed systems is the fact
that BitTorrent has a protocol extension that builds its own **network
congestion** management algorithm: the uTP protocol.  A distributed system is
difficult to evaluate under stress, and network congestion is a form of stress
that a system might be under.  Several multi-threaded programs (akin of
BitTorrent clients) talking to each other can produce network congestion,
network congestion was the major BitTorrent drawback before the uTP extension.

Unfortunately, documentation on uTP is not vast.  uTP is described only in the
BitTorent protocol extension that proposes it, and even there some parts are
left to the implementation.  Studying the code of the BitTorrent clients that
implement uTP and writing a client that can communicate over uTP are the best
options to understand uTP.

(now some extra **personal** comments about the text)

Some 2-3 years ago i've bought three books: One on x86 Assembler and two on
Pentesting.  Yet, i have not had a chance to read them (i bought way more books
at that time and there was always something more urgent to read).  Maybe i'm
idealising both (pentesting automation and assembler analysis) based on what i
skimmed through the books, and maybe i'll have a completely different idea once
i look into it more deeply.  But i guess i need to try understanding both areas
better; and, i guess that, both areas are interesting enough to pursue.

I've used "I" and "my" a couple of times in the text (mostly in the part about
assembler), this is something that will need to be changed to include this text
in the report.  But let's leave that change for later.

