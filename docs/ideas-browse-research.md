# How other products show a catalog that grows

You asked how other products handle this. The question is real: Fynd plans
about ten fields and a few hundred proposals, and the home page cannot hold
both. This document records what four real products do today, and one piece of
published research. Each product was opened and read on 1 January 2027.

## The four products

### arXiv

The home page at arxiv.org is the category directory, and nothing else. It
lists eight disciplines. Computer science alone carries more than thirty
subcategories. No individual paper appears anywhere on that page. A search box
sits at the top. The site holds more than 3.2 million papers and the home page
shows none of them.

This is the closest product to Fynd, and it made the strongest choice: the
items never reach the home page at all.

### GitHub Topics

The topics directory is its own page at github.com/topics, not the home page.
It shows about fifteen featured topics as cards. Each card has an icon, the
topic name and one sentence of description. Under the cards, a "Popular topics"
section lists ten more as plain text links, with no cards and no descriptions.

Two things are worth copying. The directory lives on its own route. The page
shows a chosen subset, not everything.

### Hugging Face models

This page holds 3,386,461 models. There is no category home page. The page is a
left filter rail and a list. The rail groups filters under Main, Tasks,
Libraries, Languages, Licenses and Other. The Tasks group alone holds more than
48 options, and Libraries holds more than 60.

The list uses numbered paging, not infinite scroll. The paging runs to page 100.
Each row carries a thumbnail, the name, the task, the size, the update date and
the download count.

At this size the taxonomy stops being navigation and becomes a filter.

### Notion templates

The marketplace shows about eight categories as visual cards, next to a line
that reads "Browse 348 categories". The rest of the page is curated rows:
Featured templates, Featured collections, Top categories, Featured creators.

This is the clearest answer to your exact question. There are 348 categories.
The page shows eight of them and one link to the rest.

## The published research

Nielsen Norman Group names three page types.

A traditional category page shows a description, a subcategory menu and a few
featured items. It does not show the full inventory.

A product listing page shows the items with filters, and no intermediary step.

A hybrid category page puts the description and the subcategory links at the top
of the listing page itself.

Their research recommends the hybrid as the middle path. A reader who wants the
subcategory menu pauses and reads it. A reader who does not want it scrolls past
to the items.

Two further findings apply to Fynd:

- The most successful pages put the subcategory links above the listing, and
  kept them separate from the filters. This made the subcategories easier to
  find and cut the number of items a reader faced.
- For 6 to 15 subcategories, a section menu works. Past 15 subcategories, a
  category landing page works better.

Fynd plans about ten fields, which sits inside the section menu range.

## The one rule all four follow

No product puts the whole taxonomy and the whole catalog on the same page.

Each one picks a split:

- arXiv puts the whole taxonomy on one page and the items nowhere near it.
- GitHub Topics puts a subset on a dedicated page and links to the rest.
- Hugging Face drops the taxonomy page and turns the taxonomy into a filter.
- Notion shows eight of 348 categories and one link.

Fynd currently tries to do both on the home page. That is the thing none of
them do.

## What this means for Fynd

The numbers decide more than taste does.

At ten fields and a few hundred proposals, Fynd is in arXiv and Notion
territory, not Hugging Face territory. The filter-rail answer is for a catalog
of millions, and Fynd will not reach that.

So the shape the research points at is:

1. The home page advertises the catalog. It names a few fields and links on.
   This is the Notion pattern, and it is what the fields band does today.
2. One browse page holds every field. This is the arXiv pattern and the
   GitHub Topics pattern.
3. A field's page shows that field's proposals. This is the listing page, and
   `/domains/[domain]` already is one.

The part Fynd is missing is not a new page. It is the hybrid: the field's page
must carry the research areas at the top, above its proposals, separate from any
filter. That is the single finding with the most evidence behind it.

## The decision this puts in front of you

The structure above is already most of what the site has. The open question is
narrower than it looked:

1. How many fields the home page names before it links on. Notion names 8 of
   348. The band names 8 today.
2. Whether the home page names the busiest fields or the newest ones. Notion
   and GitHub both show a curated or popular subset, never the alphabet.
3. Whether a field's page gets its research areas as links above the list,
   which is the hybrid the research recommends, or keeps the dropdown it has.

None of these needs a new page.

## Sources

- [arXiv](https://arxiv.org/)
- [GitHub Topics](https://github.com/topics)
- [Hugging Face models](https://huggingface.co/models)
- [Notion templates](https://www.notion.com/templates)
- [Traditional and Hybrid Category Pages, Nielsen Norman Group](https://www.nngroup.com/articles/category-pages/)
- [UX Guidelines for Ecommerce Homepages, Category Pages, and Product Listing Pages, Nielsen Norman Group](https://www.nngroup.com/articles/ecommerce-homepages-listing-pages/)
- [Mobile Subnavigation, Nielsen Norman Group](https://www.nngroup.com/articles/mobile-subnavigation/)
