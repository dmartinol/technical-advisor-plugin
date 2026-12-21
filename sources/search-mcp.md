# search-mcp MCP reference

The `search-mcp` server provides search over Red Hat product information. Its exposed tools cover Knowledge Base articles, official documentation, CVE records, errata, compliance records, and a unified search index. Results include source URLs (`view_uri`) for opening the underlying records.

This supplied reference records a `search-mcp` tool inventory dated 2026-12-21. It is not proof that the endpoint configured in this repository exposes those tools. In the local Codex environment checked for this PoC, `redhat_docs_search` and `redhat_docs_fetch` were exposed, but `search_docs`, `search_kbase`, and `search_unified` were not. See [MCP integration status](../docs/mcp-integration-status.md) for observed endpoint details. Tool descriptions in this reference mention lifecycle and end-of-support search, but **`search_lifecycle` is not part of the documented tool list**. The unified index may return lifecycle content; there is no dedicated lifecycle tool in this inventory.

## Capabilities

| Need | Tool | What it searches |
| --- | --- | --- |
| Troubleshooting and solutions | `search_kbase` | Red Hat Knowledge Base articles and solutions |
| Product guides and references | `search_docs` | Official English product documentation |
| Vulnerabilities | `search_cve` | Red Hat CVE records, including severity, affected product, and fix state |
| Patches and advisories | `search_errata` | RHSA security advisories, RHBA bug fixes, and RHEA enhancements |
| Certifications and standards | `search_compliance` | Product compliance records, including standards, regions, and industries |
| Broad or uncertain searches | `search_unified` | All indexed content types; useful for discovery or when a specialized search is insufficient |
| Valid CVE filter values | `get_cve_filters` | Exact product and fix-state values accepted by `search_cve` |
| Valid errata filter values | `get_errata_filters` | Exact product, variant, version, and architecture values accepted by `search_errata` |

Prefer the specialized search tool when the content type is known. Use `search_unified` to discover relevant content types, search across several types, or broaden an unsuccessful specialized search.

## Search tools

All six search tools require a `query` string. They accept `start` for paging, `rows` (maximum 50), `sort`, `semantic_rerank`, and `include_facets`. Set `include_facets=true` to discover valid filter values before filtering. Set `semantic_rerank=false` for exact identifiers, error codes, and other terms where literal matching matters. Responses report `status`, `num_found`, `documents`, `query_time_ms`, and `message`; optional `facets` appear when requested.

### `search_kbase`

Search troubleshooting articles, solutions, how-to material, and technical references. Optional `product` is a list of up to 20 exact product names taken from `facets.standard_product`; multiple names use OR logic. Documents include title (`allTitle`), `abstract`, `view_uri`, `product`, `issue`, and `issueTag`. Example: `search_kbase({"query":"kernel panic","include_facets":true})`.

### `search_docs`

Search official English installation guides, configuration references, release notes, and other documentation. Optional `product` is a list of up to 20 exact names from `facets.standard_product` with OR logic. Documents include `title`, `abstract`, and `view_uri`. Example: `search_docs({"query":"OpenShift networking","include_facets":true})`.

### `search_cve`

Search vulnerability records by description or CVE ID. Options include `product` and `fix_state` (exact strings from `get_cve_filters`), `severity` (up to 10 exact values from facets), and `affecting_redhat` to exclude CVEs that do not affect Red Hat. Allowed sort fields: `score`, `cve_threatSeverityLevel`, `cve_publicDate`, `lastModifiedDate`, `id`. Documents include `title`, `cve_synopsis`, `cve_details`, `cve_statement`, `cve_publicDate`, `platform_state_string`, and `view_uri`. Severity facets appear as `facets.cve_threatSeverity`. For a CVE ID, use `semantic_rerank=false`.

### `search_errata`

Search Red Hat advisories and patches. Options include exact `product`, `product_variant`, `product_version`, and `product_architecture` values discovered with `get_errata_filters`; `advisory` (up to 3 values) and `severity` (up to 5 values) discovered from facets; and `publication_from` / `publication_to` dates in `YYYY-MM-DD` format. Allowed sort fields: `score`, `portal_publication_date`, `portal_update_date`, `portal_product_names`, `portal_severity_level`, `portal_advisory_type`, `id`. Documents include `allTitle`, `portal_synopsis`, `portal_severity`, `portal_advisory_type`, `portal_product_names`, `portal_CVE`, `portal_BZ`, `portal_publication_date`, and `view_uri`. Use `semantic_rerank=false` for RHSA and CVE IDs.

### `search_compliance`

Search certifications and standards such as FedRAMP, FIPS, PCI DSS, and SOC. Options include `product`, `region`, and `industry`, each a list of up to 20 exact values from facets; each list uses OR logic. Use `query="*"` with filters to browse records for a product, region, or industry. Documents include `allTitle`, `name`, `abstract`, `view_uri`, `lastModifiedDate`, `product`, `industries_list`, and `regions`. Use `semantic_rerank=false` for certification IDs or exact standard names.

### `search_unified`

Search across all indexed Red Hat content types. Use `include_facets=true` to see matching `facets.documentKind` values, then route to a specialized tool if one fits. Optional `doc_type` accepts up to 13 exact document-kind names from those facets with OR logic. Allowed sort fields: `score`, `lastModifiedDate`, `id`. Documents include `id`, `allTitle`, `abstract`, `view_uri`, `documentKind`, `lastModifiedDate`, and `standard_product`.

## Filter discovery tools

### `get_cve_filters`

Call before applying `product` or `fix_state` to `search_cve`. Pass `product_search` as a case-insensitive name, substring, or abbreviation, optionally with a version (for example, `"rhel 9"` or `"ocp"`). Omitting it lists all products. The response contains `products`, `fix_states`, `product_states`, `total_products`, `query_time_ms`, and `message`. Choose the most specific matching product and pass its exact name to `search_cve`.

### `get_errata_filters`

Call before applying product filters to `search_errata`. Pass `product_search` as a case-insensitive name, substring, or abbreviation, **without a version** (for example, `"rhel"`). Omitting it lists all products. The response contains facets for `portal_product`, `portal_product_variant`, `portal_product_version`, and `portal_architecture`, plus `total_products`, `query_time_ms`, and `message`. Use the returned exact values in `search_errata`; put versions in `product_version`.

## Typical workflows

1. Identify the content type and call its specialized search tool.
2. If a filter is needed, discover its exact values using `include_facets=true` or the appropriate filter discovery tool. Do not guess filter values.
3. Page with `start` and `rows` if needed, and open `view_uri` to inspect the source record.
4. If the specialized search is insufficient, use `search_unified` for broader discovery.

Examples:

```text
get_cve_filters({"product_search":"rhel 9"})
search_cve({"query":"openssl","product":"<exact returned product>","fix_state":"<exact returned state>"})

get_errata_filters({"product_search":"rhel"})
search_errata({"query":"openssl","product":"<exact returned product>","product_version":"<exact returned version>"})

search_unified({"query":"OpenShift networking","include_facets":true})
```
