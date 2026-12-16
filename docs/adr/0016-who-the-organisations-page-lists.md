# 0016. Who the Organisations page lists

On 16 December 2026 Royce approved `/organisations`, grouped by ministry, with each name opening a Hansard search. It is not built yet.

An organisation qualifies when tied to the Government and named in at least 50 reports, counting all its names. Below 50, include today's statutory boards and public hospitals, or a body someone requests. A tie means being part of Government, being set up by it, having it as largest owner directly or through Temasek or a statutory board, or having a public job under an Act. A licence or contract alone does not qualify.

The threshold asks whether Parliament said enough for readers to come looking. Boards and hospitals belong together: Changi General Hospital without Sengkang General Hospital looks like a mistake. Only statutory boards would omit SMRT and Temasek. Listing every name found would include mostly names mentioned in few reports.

That day, 272 names were listed, 21 earlier names were found through a listed organisation's link, and 455 were left off. Keep all 748 in one file in `api/`, since names left off can reach 50 later.

Read each listed name's search for other meanings before counting reports. On 1 January and 1 July a job recounts names left off and opens a GitHub issue, never changing the page. A person checks each name: PDF means both People's Defence Force and the file format. Of 52 reports printing either, 44 mean the force.

The page prints no counts, so makes no ranking (ADR 0015). It never calls the organisations government bodies: some, such as NTUC, are only loosely tied.

The cost is a list kept by hand. The job cannot find a body nobody has saved.
