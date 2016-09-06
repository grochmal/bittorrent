# Methodology

To understand security aspects we need to analyse the BitTorrent clients.  Two
common approaches of analysing (or testing) software are black box and white
box analysis.  The black box approach analyses the software without in deep
knowledge about its architecture, i.e. the software is treated as a black box.
White box analysis tries to understand and algorithmically analyse the
architecture of the software.  In-between approaches exist, and are often
referred as grey box techniques.

Black, white or grey box techniques are not used exclusively to find security
flaws, although they are most often used to do so.  These techniques of
analysis can be used to discover several software properties, not necessarily
related to security.  Nevertheless, we propose the use of black box, grey box
and white box techniques to analyse BitTorrent clients in search for security
flaws.

## Black box

Penetration testing is the most common black box technique used to find
security flaws.  During penetration testing we use known exploits - scripts
that trigger security flaws - to test new software.  We also may combine parts
of these know exploits and produce pseudo-new exploits.  To perform the testing
itself we will use metasploit\ref{}, the most influential penetration testing
tool today\ref{}.

Metasploit is a commercial product, developed by rapid7\ref{}; it is ever
evolving and new exploits are added almost daily.  The fact that metasploit is
kept up to date is the biggest contributor to its success.  The tool is
complex, it is not only a collection of exploits but also a full scripting and
reporting engine, but fortunately its documentation is
extensive\ref{}\ref{}\ref{}\ref{}.  The process of combining part of existing
exploits into pseudo-new exploits is particularly convoluted.  A good deal of
reading will need to be put into understanding it but there is no lack of
material to read. The understanding of Metasploit will provide us with a good
understanding of where penetration testing stands today.

Metasploit is also a reporting tool\ref{}.  In the industry, the final report
from a penetration test is the most important outcome of it.  The metasploit
engine stores the logs off all tests performed during the penetration test and
can perform searches and aggregation on this log data.  For the purposes of
studying a single program the reporting engine is not attractive, but for a
distributed system akin of BitTorrent the metasploit reporting engine might be
a useful tool to understand what happens in the network.

Alternatives to metasploit exist.  The major argument against metasploit is its
execution speed.  Written in ruby, an interpreted language, metasploit cannot
compete with compiled competitors.  Python is the next choice in the
penetration testing community, thanks to its huge number of libraries and
packages\ref{}\ref{}.  Still, the approach of the alternative tools to
metasploit in the form of several python packages often deviates from the black
box approach and enters the grey box territory.

## Grey box

Fuzzing is the most common grey box technique.  It is not offered or
facilitated by metasploit but can be made easier by several of its
competitors\ref{}.  Grey box techniques, fuzzing included, can find unknown
exploits.  Once we black box techniques cannot tell us anything more about
BitTorrent flaws related to security, we will focus on fuzzing.

The metaploit alternatives excel a fuzzing\ref{} but are mostly programming
solutions, not a tool set.  We will need out own communication with the
BitTorent clients and/or network before attempting the fuzzing.  We will
produce a simple BitTorrent client, capable of communicating over all protocols
involved, to feed fuzzed input to the actual BitTorrent clients.

yay, found a ref:
https://labs.mwrinfosecurity.com/blog/2014/12/10/faster-fuzzing-with-python/

## White box

Code auditing and debugging are other ways of discovering security critical
bugs.  And as this means that we are analysing the architecture of the
software, these are classified as white box techniques.  Once we exhaust what
can be achieved with black box and grey box techniques we will turn to these
white box techniques in order to explore BitTorrent further.

BitTorrent clients are written in a plethora of different programming
languages and several of them are closed source, moreover, the most popular
BitTorrent clients are closed source.  Therefore source code auditing might
prove to be very difficult.  The fact that clients are written in different
programming languages makes the debugging (each client in its own language
debugger) of each client impossible to compare with another client.  A
different approach to debugging will need to be taken: debugging at assembly
level.

Debugging at a low level makes sense for security purposes, as the majority of
security flaws happen during the communication of a piece of software with the
operating system or another piece of software (which also means communication
with the operating system that is mediating).  In other words the vast majority
of security flaws happen close to system calls; and system calls are easily
recognisable at the assembly level, no matter which programming language the
BitTorrent client has been written in.

To analyse software at the assembly level we will need to disassemble it first.
The most popular disassembler is currently IDA Pro\ref{}.  IDA Pro present
disassembled patterns (function calls, data structures or system calls) as a
net of interconnected nodes.  There is a lot of guess work in the discovery of
these patterns but several standards make things easier.

One weakness of IDA Pro is that it does not follow function pointers, a
necessity is analysing software that runs inside a virtual machine (e.g. Java
or Python).  An alternative to IDA Pro that does follow function pointers is
jakstab\ref{}.  jakstab is not as user friendly or popular as IDA Pro but it
shall be much more useful when analysing BitTorrent clients written in
languages that run on a virtual machine.

Still, the most popular BitTorrent client today is uTorrent, which is written
in C++ and it is closed source.  IDA Pro shall prove sufficient to disassemble
and analyse this client.  C++ code shall not depend too deeply on function
pointers.

## Concurrency

Contrary to language specific debuggers, disassemblers do not deal with
concurrency.  To be fair, even most debuggers struggle to deal with concurrency
effectively.  BitTorrent is concurrent by design and, therefore, it will
present us with a challenge on how to analyse it.

On the other hand, if successful, the disassembly analysis of hugely concurrent
software can be used to analyse completely distinct pieces of software not
necessarily related to BitTorrent.

