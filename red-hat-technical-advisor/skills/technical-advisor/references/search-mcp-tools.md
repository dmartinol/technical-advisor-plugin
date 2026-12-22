# Red Hat Knowledge Search MCP reference

This reference summarizes the supplied Search MCP tool inventory and schemas. It does not prove that a target host has connected to the server or exposes these tools. Before searching, inspect the host's actual tool inventory and the selected tool's schema. Use only tools and fields that are present.

## Choose a source type

| Request | Specialized search | Filter discovery |
| --- | --- | --- |
| Troubleshooting articles and solutions | `search_kbase` | `include_facets=true` for exact product values |
| Product guides, configuration, and release notes | `search_docs` | `include_facets=true` for exact product values |
| Vulnerability status or a CVE ID | `search_cve` | `get_cve_filters` for product and fix-state values |
| Security, bug-fix, or enhancement advisory | `search_errata` | `get_errata_filters` for product, variant, version, and architecture |
| Certification, regulation, or standard | `search_compliance` | `include_facets=true` for exact product, region, and industry values |
| Broad discovery across content types | `search_unified` | `include_facets=true` to discover matching document kinds |

Prefer a specialized search when the requested source type is known. Use unified search to discover likely content types or broaden an unsuccessful specialized search. If the specialized tool is unavailable, state the source gap rather than treating a different search type as equivalent.

## Search behavior

The supplied tool descriptions use a `query` string and may support paging (`start`, `rows`), sorting, semantic reranking, and facets. Inspect the live schema before passing optional fields. Set `semantic_rerank=false` for literal identifiers such as CVE and RHSA IDs when the selected tool supports it. Use exact filter values returned by that tool's facet or filter-discovery call; do not guess them.

- `search_kbase` searches troubleshooting and solution material. Results may include `allTitle`, `abstract`, `view_uri`, `product`, `issue`, and `issueTag`.
- `search_docs` searches official product documentation. Results may include `title`, `abstract`, and `view_uri`.
- `search_cve` searches vulnerability records. The supplied schema describes `product`, `fix_state`, `severity`, and `affecting_redhat` filters; use `get_cve_filters` before applying product or fix-state filters. Results may include `title`, CVE details, affected-platform state, and `view_uri`.
- `search_errata` searches Red Hat advisories and patches. The supplied schema describes exact product, variant, version, architecture, advisory, severity, and date filters; use `get_errata_filters` before applying product filters. Results may include `allTitle`, synopsis, severity, advisory type, product names, CVE references, publication dates, and `view_uri`.
- `search_compliance` searches certification and standards records. The supplied schema describes product, region, and industry filters; use values returned by facets. Results may include `allTitle`, `name`, `abstract`, `view_uri`, product, industries, and regions.
- `search_unified` searches across indexed content types. Use facets to discover document kinds before applying a `doc_type` filter. Results may include `id`, `allTitle`, `abstract`, `view_uri`, `documentKind`, and product metadata.

## Filter discovery

- `get_cve_filters` accepts a product search term and returns exact product and fix-state values for `search_cve`. The supplied description says to pass the most specific matching product.
- `get_errata_filters` accepts a product search term and returns exact product, variant, version, and architecture values for `search_errata`. The supplied description says not to include a version in the discovery term; select the exact version from the returned values.
- For other filters, request facets from the relevant search and use the exact values returned by that tool.

## Evidence and applicability

Search results and abstracts are leads, not proof that a procedure applies to the user's environment. Check product, version, platform, and other relevant conditions. Put the returned title, relevant excerpt, and exact `view_uri` or URL beside the claim it supports. If results expose only an abstract and a separate fetch tool is available and needed, fetch the source and cite the returned content; otherwise say that the claim rests on the abstract. Do not claim to have read material the tools did not return.
