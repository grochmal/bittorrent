# Boot sequence

It is required that the boot sequence for a torrent prepare the static metadata
from the .torrent file, verify the current state of the files on disk and
compare them to a complete torrent, and keep state between different boots of
the same torrent.  In other words, to start a torrent we will need to keep the
metadata in memory all the time as it will be needed during the download of the
files in the torrents.  At each boot we will also need to verify whether the we
have or not the files already on disk and whether they are complete.  Verifying
the files will allow us to check whether we shall continue downloading the
torrent or just seed it.  During the download metadata is transfered from
trackers and between peers, we will need to keep this metadata in a file
between reboots.

## Runtime metadata file
