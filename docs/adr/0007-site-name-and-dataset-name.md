# 0007. Site name and dataset name

On 27 October 2026 the website moved to openhansard.sg and took the name Open Hansard, while the dataset in `openhansard/hansard-scraper` kept the name Singapore Parliamentary Record.

The website uses Open Hansard everywhere a visitor sees it: the header wordmark, page titles, link previews, OpenAPI title, basic-auth realm, and this repo's README banner.

Until that move, the README banners in both repos read "Singapore Parliamentary Record", and the scraper's README asks data users to cite it as "Royce Hoe (2026). *Singapore Parliamentary Record*. GitHub. https://github.com/roycehoe/hansard-scraper". Because existing citations carry the dataset's name, renaming the dataset would leave those citations pointing at a name the repo no longer uses. The scraper keeps its name, banner, and citation, updating only its links to the website. Internal identifiers that no visitor sees, such as the DigitalOcean app name, Docker image tag, and `hansard_api` role, keep `hansard`.
