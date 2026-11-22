# Three chapters of Margin of Safety, as tagged XML

## What these files are

This folder holds three chapters of a value-investing book for FIN 67110 Mastering AI for Finance:

> Klarman, S. A. (1991). *Margin of Safety: Risk-Averse Value Investing Strategies for the Thoughtful Investor.* HarperCollins.

The book is out of print. The course reads Chapter 10 in Week 4, where you feed a book chapter to your coding agent to turn a value-investing book into a skill.

The three files in this folder are:
- `klarman-ch01-speculators-and-unsuccessful-investors.xml` (Chapter 1)
- `klarman-ch06-value-investing-the-importance-of-a-margin-of-safety.xml` (Chapter 6)
- `klarman-ch10-areas-of-opportunity-for-value-investors.xml` (Chapter 10)

Each file holds one chapter. We cut each chapter from the book's XML. We added nothing and corrected nothing.

## How the file was made

Someone scanned the printed book. Adobe Acrobat's Paper Capture ran OCR (optical character recognition) on the scan. Acrobat's "Save as XML" then wrote the tagged PDF out as XML.

The root element is `TaggedPDF-doc`. Each element tag marks one part of the document:
- `Sect` is a chapter.
- `H1`, `H3` or `H4` is a heading.
- `P` is a paragraph.
- `L` is a list with `LI` items.
- `Table` is a table with `TR`, `TH` and `TD` elements.
- `Figure` is a figure.

## Why an agent reads XML better than a PDF

The XML tags carry the structure of the chapter. They show which line is a heading, where a paragraph ends, and what is a table cell. The text comes in reading order. Most page furniture is gone.

A PDF gives an agent positioned characters. The agent then has to guess the structure. A plain text export loses the structure altogether.

## What to expect in the text

OCR errors stay as they are in these files. For example, "Pinancial" appears for "Financial", and "Streef" appears for "Street". Hyphenation breaks words across lines. A few headings sit inside `P` elements instead of heading elements. Some page furniture remains: a running head with its page number appears as a short `P` element between paragraphs, and a figure's image file is not in this folder.

Expect your agent to meet such errors in any scanned source. Make your agent quote the source line whenever it uses a number.

## The rule

These files are for this class only. The book is in copyright. Do not post, share or push these files anywhere, including a public repository. The course's own pages never carry the text.
