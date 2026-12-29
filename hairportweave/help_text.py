"""One-page guide, in the order of the work."""
from .language import txt
GUIDE = (
    ('Choosing the game', 'Pick the game the hairstyle comes from. The Sims 4 is the first one. The others are shown to tell you what is being prepared.',),
    ('Choosing the hairstyle', 'Choose the folder that contains your files, then the hairstyle. The original file is never changed.',),
    ('Adjusting the result', 'The program places the hairstyle on a head of FFXIV. The tools on the right then correct it, for each race.',
     'Hair: Clear the ears and Lift off the skin act by themselves. The other tools move, smooth or remove strands.'),
    ('Good to know', 'Below the preview, check the races that should get the hairstyle. Women and men can share it.',
     '“Replaces” chooses which hairstyle of FFXIV gives way to the new one: your character must wear that one.',
     '“Second colour” places the highlights of your character: strands, one half, or the lower part. The colour brush then adds some by hand, and the colour eraser takes some off. The paint bucket colours a whole strand in one click; on the hairstyles of the game, it is often a larger part.',
     'Hairstyles belong to their authors and to the publishers of the games: ask before sharing a pack.'))


def guide(): return '<h2>Hairportweave</h2>' + ''.join('<h3>' + txt(t) + '</h3>' + ''.join('<p>' + txt(l) + '</p>' for l in lines) for t, *lines in GUIDE)
def about(): return ''.join('<p>' + txt(line) + '</p>' for line in ABOUT)


ABOUT = ('Hairstyles from other games, for your FFXIV character.', 'Everything stays on your computer. Check the result in game before using the pack.', 'Open source · MIT license')
