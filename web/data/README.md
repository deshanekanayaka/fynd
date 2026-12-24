# The file the pages are built from

`site.json` holds every published idea, and the build reads it and nothing else. `fynd export`
writes it, from the project root:

    fynd export

The file is not in the repository, because a copy kept here goes stale and then the build shows
old ideas without saying so. If it is missing, the build stops and names the command above.

`site.example.json` is example data, so that `npm run build` works on a checkout with no database.
Every title, sentence, paper and link in it is made up, and the example says so in its own text. To
build with it:

    cp data/site.example.json data/site.json

Replace it with a real export before you publish anything.
