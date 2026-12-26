# Missing WooCommerce variations in a Google Shopping feed

**Three sizes before. Three after. Medium is gone.** A count would pass this refresh. Comparing item IDs catches it. The catalog tells you which setting to check first.

| Size | SKU | [Before](all.xml) | [Same count](swap.xml) | [Default only](default-only.xml) |
| --- | --- | --- | --- | --- |
| Small | 001 | Present | Present | Present |
| Medium | 002 | Present | Missing | Missing |
| Large | 003 | Present | Present | Missing |
| XL | 004 | Absent | Present | Absent |

These are two separate experiments on a fictional shirt. In each, start at **Before**. The reason to investigate Medium changes between the two.

## Before comparing a real store

Use a fresh catalog and two complete feeds for the same channel, country and language. Confirm the same ID mapping and variation rules on both runs. A stale catalog can make a disabled size look active. The default-only example below deliberately breaks the rule about matching settings.

## Which file should you open next?

**Same count.** Compare [the original catalog](catalog.csv) with [the catalog after the swap](catalog-swap.csv). Medium changed from published to private. XL went the other way. Both kept their stock and price. Check whether that change was intentional before touching a feed filter.

**Default only.** Use the original catalog again. Small, Medium and Large are still published under the same parent. In this run we deliberately asked the generator for only the default variation, Small. Check the variation selection rule. The export alone cannot prove which setting caused a loss in another store.

**A false alarm.** [This file](same-products-by-id.xml) contains the original three sizes keyed by product ID. Comparing raw strings against SKUs makes all three look missing. Match the ID and SKU columns in the catalog first. Stop if the mapping is ambiguous.

**After a fix.** Compare the [fresh export](restored.xml) with the original baseline, keeping the same channel, market, language and identifier. Verify that the expected IDs returned. Merchant Center approval is a separate check.

## Run the four checks locally

Use **Code → Download ZIP**, extract it and open the folder. No store access needed. The tables above work without Python. For a repeatable check, run the following with Python 3.9 or newer.

```sh
python check.py
```

The four checks cover the swap, default-only selection, ID mapping and restoration. [CSV before](all.csv) and [CSV after](swap.csv) let you test a CSV importer against the same swap. Keep identifiers as text so 002 stays 002. The script checks only these fixtures. Never upload private catalogs to a public issue.

## How the files were made

We ran WordPress 7.1.5 with [WooCommerce 11.4.1](https://wordpress.org/plugins/woocommerce/) and [Product Feed PRO 13.6.0](https://wordpress.org/plugins/woo-product-feed-pro/) in a disposable local store. We created a variable shirt with four sizes and Small as the default. The WooCommerce product CSV exporter produced the catalogs. We called the feed generator in code with a Google Shopping mapping for ID, title, availability and price. The XML channel link and description have been replaced. Item data is unchanged.

In our test the generator’s internal `products_count` stayed at 4 for both the three-item and one-item XML files. That field tracks products to process. Count the actual item elements when checking the file. This test documents controlled settings, not a plugin defect. The feeds are minimal diagnostic examples. Do not submit them to a shopping platform.

## Using this with a larger catalog

If you only need to check one size, look up its mapped ID in both exports and check the parent row. For repeated reviews, I sell [Variation Ledger](https://macouinea.gumroad.com/l/variation-ledger?utm_source=github&utm_medium=repository&utm_campaign=feed_fixtures), a US$19 offline desktop tool that sorts missing IDs by catalog signals. These examples work independently of it.

To reproduce the distinction in the tool, select SKU and use all.xml as the earlier feed for both runs.

| Catalog | Latest feed | Expected result |
| --- | --- | --- |
| catalog-swap.csv | swap.xml | 002 under Catalog flag |
| catalog.csv | default-only.xml | 002 and 003 under Check feed |

The tool counts additions without listing their IDs. In this example you can identify XL in the XML or with check.py. Settings and catalog dates need manual verification.

Independent example. No affiliation with WooCommerce, AdTribes or Google.
