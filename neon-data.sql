--
-- PostgreSQL database dump
--

\restrict RWaIhLBfKs1jztatZh8zyDUc1yhWNrUkjDWKcNoNkBkHnoc38d89bESDByPOwvf

-- Dumped from database version 18.7 (70668ff2)
-- Dumped by pg_dump version 18.7 (Ubuntu 18.7-0ubuntu0.26.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: auth_group; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.auth_group (id, name) FROM stdin;
\.


--
-- Data for Name: auth_group_permissions; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.auth_group_permissions (id, group_id, permission_id) FROM stdin;
\.


--
-- Data for Name: auth_permission; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.auth_permission (id, name, content_type_id, codename) FROM stdin;
1	Can add log entry	1	add_logentry
2	Can change log entry	1	change_logentry
3	Can delete log entry	1	delete_logentry
4	Can view log entry	1	view_logentry
5	Can add permission	2	add_permission
6	Can change permission	2	change_permission
7	Can delete permission	2	delete_permission
8	Can view permission	2	view_permission
9	Can add group	3	add_group
10	Can change group	3	change_group
11	Can delete group	3	delete_group
12	Can view group	3	view_group
13	Can add user	4	add_user
14	Can change user	4	change_user
15	Can delete user	4	delete_user
16	Can view user	4	view_user
17	Can add content type	5	add_contenttype
18	Can change content type	5	change_contenttype
19	Can delete content type	5	delete_contenttype
20	Can view content type	5	view_contenttype
21	Can add session	6	add_session
22	Can change session	6	change_session
23	Can delete session	6	delete_session
24	Can view session	6	view_session
25	Can add community issue	7	add_communityissue
26	Can change community issue	7	change_communityissue
27	Can delete community issue	7	delete_communityissue
28	Can view community issue	7	view_communityissue
29	Can add community comment	8	add_communitycomment
30	Can change community comment	8	change_communitycomment
31	Can delete community comment	8	delete_communitycomment
32	Can view community comment	8	view_communitycomment
33	Can add complaint	9	add_complaint
34	Can change complaint	9	change_complaint
35	Can delete complaint	9	delete_complaint
36	Can view complaint	9	view_complaint
37	Can add complaint update	10	add_complaintupdate
38	Can change complaint update	10	change_complaintupdate
39	Can delete complaint update	10	delete_complaintupdate
40	Can view complaint update	10	view_complaintupdate
41	Can add community reaction	11	add_communityreaction
42	Can change community reaction	11	change_communityreaction
43	Can delete community reaction	11	delete_communityreaction
44	Can view community reaction	11	view_communityreaction
45	Can add notification	12	add_notification
46	Can change notification	12	change_notification
47	Can delete notification	12	delete_notification
48	Can view notification	12	view_notification
49	Can add community report	13	add_communityreport
50	Can change community report	13	change_communityreport
51	Can delete community report	13	delete_communityreport
52	Can view community report	13	view_communityreport
53	Can add community issue update	14	add_communityissueupdate
54	Can change community issue update	14	change_communityissueupdate
55	Can delete community issue update	14	delete_communityissueupdate
56	Can view community issue update	14	view_communityissueupdate
57	Can add direct message	15	add_directmessage
58	Can change direct message	15	change_directmessage
59	Can delete direct message	15	delete_directmessage
60	Can view direct message	15	view_directmessage
61	Can add resident connection	16	add_residentconnection
62	Can change resident connection	16	change_residentconnection
63	Can delete resident connection	16	delete_residentconnection
64	Can view resident connection	16	view_residentconnection
65	Can add estate	17	add_estate
66	Can change estate	17	change_estate
67	Can delete estate	17	delete_estate
68	Can view estate	17	view_estate
69	Can add estate membership	18	add_estatemembership
70	Can change estate membership	18	change_estatemembership
71	Can delete estate membership	18	delete_estatemembership
72	Can view estate membership	18	view_estatemembership
73	Can add resident profile	19	add_residentprofile
74	Can change resident profile	19	change_residentprofile
75	Can delete resident profile	19	delete_residentprofile
76	Can view resident profile	19	view_residentprofile
77	Can add password reset otp	20	add_passwordresetotp
78	Can change password reset otp	20	change_passwordresetotp
79	Can delete password reset otp	20	delete_passwordresetotp
80	Can view password reset otp	20	view_passwordresetotp
81	Can add registration email verification	21	add_registrationemailverification
82	Can change registration email verification	21	change_registrationemailverification
83	Can delete registration email verification	21	delete_registrationemailverification
84	Can view registration email verification	21	view_registrationemailverification
85	Can add security rate limit	22	add_securityratelimit
86	Can change security rate limit	22	change_securityratelimit
87	Can delete security rate limit	22	delete_securityratelimit
88	Can view security rate limit	22	view_securityratelimit
\.


--
-- Data for Name: auth_user; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.auth_user (id, password, last_login, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined) FROM stdin;
6	pbkdf2_sha256$1000000$AiokUEwEnSHZkZCiTTh7u5$ved3Z4gm+TZFJ0oivnXJPkre75C69AUHL7EWHivTal8=	2026-12-22 13:13:18.125648+00	f	srguptajyoti@gmail.com	A	B	srguptajyoti@gmail.com	f	t	2026-12-22 11:44:47.811323+00
11	pbkdf2_sha256$1000000$XJxuALIfmR3N9oYpe9epjd$uBf95DanHfiGXtGY9SisfJEEP+OsK9GEVKVoe54Zvck=	2026-12-25 13:25:10.860519+00	f	devresident	Resident	Test	devresident@example.com	f	t	2026-12-24 23:00:07.780287+00
10	pbkdf2_sha256$1000000$tRbfWy6PwDWWzKxzzva6XF$ychiA8jI6NFGuohdGFgblGNP6Srep0LKMZ4jfZcxsD8=	2026-12-22 22:36:23+00	f	D2	Ankit	M	ankitmaskara2008@gmail.com	f	t	2026-12-22 22:36:21+00
12	pbkdf2_sha256$1000000$dCWNzij5R2U3IAA6S2g1FO$qp2YGrGnLHFR6I9NfPSXrvDPnI4mhLuE2uauvL50BO4=	2026-12-25 13:54:13.697859+00	f	devdirector	Director	Test	devdirector@example.com	f	t	2026-12-24 23:00:09.808196+00
1	pbkdf2_sha256$1000000$rBl9HrchJtRkh4ZS2kyOBr$RHUXIjhZ3T2nuIdsKLhbdHiclYECcAUZKyrskCFDD8k=	2026-12-25 18:03:14.59017+00	t	jgupta	Jyoti	Gupta	srguptajyoti@gmail.com	t	t	2026-12-21 09:19:11.201433+00
9	pbkdf2_sha256$1000000$lX2rjim7Wp5wAhBbHkd34y$Z9/dOSF8tjUPxccHr+mfoFAq49KhoS6cEvf/j6m3pKM=	2026-12-25 18:05:26.897855+00	f	d1	D1	1	jyoti.gupta.shreer@gmail.com	f	t	2026-12-22 12:42:44.815945+00
14	pbkdf2_sha256$1000000$GcB50dSzGZhgZnkrBgTLRY$LrrgP0qY1gD/incEPa0LSgO9Kd9esz3WtiQTzbNTPHU=	2026-12-25 18:08:01.498039+00	f	ankitmaskara	Ankit	Maskara	maskara.ankit@gmail.com	f	t	2026-12-25 13:13:42.420721+00
13	pbkdf2_sha256$1000000$8h5ztIiOiqVZxmStbG5gJ1$YUKwLqU8nsq+VqISwziE9+2DxzVUL/cPm9LhZlvUa5s=	\N	f	devmanagement	Management	Test	devmanagement@example.com	f	t	2026-12-24 23:00:12.090825+00
\.


--
-- Data for Name: auth_user_groups; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.auth_user_groups (id, user_id, group_id) FROM stdin;
\.


--
-- Data for Name: auth_user_user_permissions; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.auth_user_user_permissions (id, user_id, permission_id) FROM stdin;
\.


--
-- Data for Name: complaints_communitycomment; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_communitycomment (id, message, is_approved, created_at, author_id, issue_id) FROM stdin;
14	This issue aggravates in winters, please channelize necessary efforts to solve this. Thank you.	t	2026-12-25 13:29:37.940272+00	14	19
\.


--
-- Data for Name: complaints_communityissue; Type: TABLE DATA; Schema: public; Owner: estatevoice_app
--

COPY public.complaints_communityissue (id, title, area, summary, status, published, created_at, updated_at, raised_by_id, show_author, share_count, assigned_to_id, closed_at, picked_at, estate_id, image, assigned_to_service) FROM stdin;
21	Community test issue 14	Shared estate area	Development community issue number 14.	submitted	t	2026-12-24 23:00:14.552739+00	2026-12-24 23:00:14.552757+00	11	f	2	\N	\N	\N	2		
25	Community test issue 18	Shared estate area	Development community issue number 18.	closed	t	2026-12-24 23:00:14.655164+00	2026-12-25 13:55:34.590471+00	11	f	0	9	2026-12-25 13:55:34.59038+00	2026-12-25 13:27:47.756623+00	2		
9	Community test issue 2	Shared estate area	Development community issue number 2.	submitted	t	2026-12-24 23:00:14.277136+00	2026-12-24 23:00:14.277143+00	11	f	0	\N	\N	\N	2		
10	Community test issue 3	Shared estate area	Development community issue number 3.	submitted	t	2026-12-24 23:00:14.299771+00	2026-12-24 23:00:14.299776+00	11	f	0	\N	\N	\N	2		
11	Community test issue 4	Shared estate area	Development community issue number 4.	submitted	t	2026-12-24 23:00:14.32251+00	2026-12-24 23:00:14.322519+00	11	f	0	\N	\N	\N	2		
13	Community test issue 6	Shared estate area	Development community issue number 6.	submitted	t	2026-12-24 23:00:14.367683+00	2026-12-24 23:00:14.36769+00	11	f	0	\N	\N	\N	2		
14	Community test issue 7	Shared estate area	Development community issue number 7.	submitted	t	2026-12-24 23:00:14.391343+00	2026-12-24 23:00:14.391358+00	11	f	0	\N	\N	\N	2		
15	Community test issue 8	Shared estate area	Development community issue number 8.	submitted	t	2026-12-24 23:00:14.414336+00	2026-12-24 23:00:14.414343+00	11	f	0	\N	\N	\N	2		
16	Community test issue 9	Shared estate area	Development community issue number 9.	submitted	t	2026-12-24 23:00:14.436853+00	2026-12-24 23:00:14.43686+00	11	f	0	\N	\N	\N	2		
17	Community test issue 10	Shared estate area	Development community issue number 10.	submitted	t	2026-12-24 23:00:14.459398+00	2026-12-24 23:00:14.459405+00	11	f	0	\N	\N	\N	2		
18	Community test issue 11	Shared estate area	Development community issue number 11.	submitted	t	2026-12-24 23:00:14.482015+00	2026-12-24 23:00:14.482023+00	11	f	0	\N	\N	\N	2		
19	Community test issue 12	Shared estate area	Development community issue number 12.	submitted	t	2026-12-24 23:00:14.505057+00	2026-12-24 23:00:14.505064+00	11	f	0	\N	\N	\N	2		
20	Community test issue 13	Shared estate area	Development community issue number 13.	submitted	t	2026-12-24 23:00:14.528274+00	2026-12-24 23:00:14.528281+00	11	f	0	\N	\N	\N	2		
24	Community test issue 17	Shared estate area	Development community issue number 17.	in_progress	t	2026-12-24 23:00:14.631338+00	2026-12-25 13:27:22.123969+00	11	f	0	9	\N	2026-12-25 13:27:22.123765+00	2		
22	Community test issue 15	Shared estate area	Development community issue number 15.	in_progress	t	2026-12-24 23:00:14.576118+00	2026-12-25 17:05:08.31655+00	11	f	0	9	\N	2026-12-25 17:05:08.316372+00	2		
27	Community test issue 20	Shared estate area	Development community issue number 20.	in_progress	t	2026-12-24 23:00:14.700908+00	2026-12-25 13:26:57.219638+00	11	f	2	9	\N	2026-12-25 13:26:57.217845+00	2		
12	Community test issue 5	Shared estate area	Development community issue number 5.	in_progress	t	2026-12-24 23:00:14.344796+00	2026-12-25 17:10:46.831201+00	11	f	0	9	\N	2026-12-25 17:10:46.830941+00	2		
31	Playground completion very slow	New construction area	Hi Dear neighbours, The new playground is very slow in completion, deadlines have missed in the past, the fencing is loosely secured and plants are not tendered propely. Please express your feedback. Thank you.	in_progress	t	2026-12-25 17:08:24.102064+00	2026-12-25 17:16:26.806004+00	14	f	0	12	\N	2026-12-25 17:16:26.805707+00	2		
23	Community test issue 16	Shared estate area	Development community issue number 16.	in_progress	t	2026-12-24 23:00:14.599949+00	2026-12-25 16:53:37.455291+00	11	f	0	9	\N	2026-12-25 16:53:37.455028+00	2		
26	Community test issue 19	Shared estate area	Development community issue number 19.	in_progress	t	2026-12-24 23:00:14.678212+00	2026-12-25 17:00:12.947984+00	11	f	0	9	\N	2026-12-25 17:00:12.947823+00	2		
32	Someone's dog's regularly poos outisde my house - updated	Parklands park	Please check the issue. I can supply photos if needed.\r\nthanks	submitted	t	2026-12-25 17:20:18.710355+00	2026-12-25 17:24:05.486202+00	14	t	0	\N	\N	\N	2		
34	Streetlight not working - updated	Parklands Park	Streetlight not working	submitted	t	2026-12-25 17:31:07.268932+00	2026-12-25 17:31:23.931077+00	14	f	0	\N	\N	\N	2		
8	Community test issue 1	Shared estate area	Development community issue number 1.	submitted	t	2026-12-22 23:00:14.248523+00	2026-12-24 23:00:14.248538+00	11	f	0	\N	\N	\N	2		
\.


--
-- Data for Name: complaints_communityissueupdate; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_communityissueupdate (id, message, status, created_at, author_id, issue_id, activity_type) FROM stdin;
7	This issue was picked up by d1 and moved to In progress. In Progress	in_progress	2026-12-25 13:26:57.227253+00	9	27	status
8	This issue was picked up by d1 and moved to In progress. In Progress	in_progress	2026-12-25 13:27:22.127623+00	9	24	status
9	This issue was picked up by d1 and moved to In progress. In Progress	in_progress	2026-12-25 13:27:47.760022+00	9	25	status
10	Closed	closed	2026-12-25 13:55:34.592655+00	9	25	status
12	This issue was picked up by d1 and moved to In progress. Acknowledged	in_progress	2026-12-25 16:53:37.457959+00	9	23	status
13	This issue was picked up by d1 and moved to In progress. Acknowledged	in_progress	2026-12-25 17:00:12.951848+00	9	26	status
14	This issue was picked up by d1 and moved to In progress. Acknowledged	in_progress	2026-12-25 17:05:08.319724+00	9	22	status
15	Acknowledged	in_progress	2026-12-25 17:10:46.834207+00	9	12	status
16	acknowledged	in_progress	2026-12-25 17:16:26.809145+00	12	31	status
18	User updated Title from “Someone's dog's regularly poos outisde my house” to “Someone's dog's regularly poos outisde my house - updated”. User updated Description from “Please check the issue. I can supply photos if needed.\r\nthank you” to “Please check the issue. I can supply photos if needed.\r\nthanks”.	submitted	2026-12-25 17:24:05.488783+00	14	32	details
19	User updated Title from “Streetlight not working” to “Streetlight not working - updated”.	submitted	2026-12-25 17:31:23.934458+00	14	34	details
\.


--
-- Data for Name: complaints_communityreaction; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_communityreaction (id, kind, updated_at, issue_id, user_id) FROM stdin;
7	like	2026-12-25 13:22:54.035852+00	27	14
8	like	2026-12-25 13:22:58.251524+00	22	14
9	like	2026-12-25 13:23:07.113619+00	14	14
10	like	2026-12-25 13:23:12.506697+00	23	14
14	like	2026-12-25 18:09:02.998755+00	34	12
\.


--
-- Data for Name: complaints_communityreport; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_communityreport (id, created_at, issue_id, reported_by_id) FROM stdin;
9	2026-12-25 13:24:53.953301+00	9	14
10	2026-12-25 13:25:05.781783+00	10	14
11	2026-12-25 13:25:11.84529+00	27	14
13	2026-12-25 15:08:34.530325+00	26	14
14	2026-12-25 16:37:16.392153+00	24	1
15	2026-12-25 16:38:12.782489+00	25	14
\.


--
-- Data for Name: complaints_complaint; Type: TABLE DATA; Schema: public; Owner: estatevoice_app
--

COPY public.complaints_complaint (id, reference, category, location, description, status, created_at, updated_at, assigned_to_id, raised_by_id, estate_id, assigned_to_service) FROM stdin;
5	EV-C4D6435A7E5E	Private test issue 1	Block 1	Development private complaint number 1.	submitted	2026-12-24 23:00:14.194177+00	2026-12-24 23:00:14.194193+00	\N	11	2	
6	EV-548ADBCAEC03	Private test issue 2	Block 2	Development private complaint number 2.	submitted	2026-12-24 23:00:14.2648+00	2026-12-24 23:00:14.264813+00	\N	11	2	
7	EV-475653B35AE8	Private test issue 3	Block 3	Development private complaint number 3.	submitted	2026-12-24 23:00:14.28857+00	2026-12-24 23:00:14.28858+00	\N	11	2	
8	EV-0F9E36EFE15F	Private test issue 4	Block 4	Development private complaint number 4.	submitted	2026-12-24 23:00:14.311023+00	2026-12-24 23:00:14.311033+00	\N	11	2	
9	EV-2FD410294346	Private test issue 5	Block 5	Development private complaint number 5.	submitted	2026-12-24 23:00:14.333725+00	2026-12-24 23:00:14.333736+00	\N	11	2	
10	EV-BBF43BADBBB6	Private test issue 6	Block 6	Development private complaint number 6.	submitted	2026-12-24 23:00:14.356041+00	2026-12-24 23:00:14.356049+00	\N	11	2	
11	EV-15AAC709D1A4	Private test issue 7	Block 7	Development private complaint number 7.	submitted	2026-12-24 23:00:14.379781+00	2026-12-24 23:00:14.379788+00	\N	11	2	
12	EV-F955B62DB2E3	Private test issue 8	Block 8	Development private complaint number 8.	submitted	2026-12-24 23:00:14.403208+00	2026-12-24 23:00:14.403216+00	\N	11	2	
13	EV-D3DBD3C19B14	Private test issue 9	Block 9	Development private complaint number 9.	submitted	2026-12-24 23:00:14.425617+00	2026-12-24 23:00:14.425625+00	\N	11	2	
14	EV-3AC4A52792C3	Private test issue 10	Block 10	Development private complaint number 10.	submitted	2026-12-24 23:00:14.448322+00	2026-12-24 23:00:14.448334+00	\N	11	2	
15	EV-9CA814A2DF88	Private test issue 11	Block 11	Development private complaint number 11.	submitted	2026-12-24 23:00:14.470635+00	2026-12-24 23:00:14.470642+00	\N	11	2	
16	EV-F0A4EDDD1C3B	Private test issue 12	Block 12	Development private complaint number 12.	submitted	2026-12-24 23:00:14.493492+00	2026-12-24 23:00:14.493501+00	\N	11	2	
17	EV-2B73CAC35131	Private test issue 13	Block 13	Development private complaint number 13.	submitted	2026-12-24 23:00:14.516786+00	2026-12-24 23:00:14.516796+00	\N	11	2	
18	EV-C3EB2DC63281	Private test issue 14	Block 14	Development private complaint number 14.	submitted	2026-12-24 23:00:14.540795+00	2026-12-24 23:00:14.540804+00	\N	11	2	
20	EV-35AD9F214AB9	Private test issue 16	Block 16	Development private complaint number 16.	submitted	2026-12-24 23:00:14.587915+00	2026-12-24 23:00:14.587923+00	\N	11	2	
23	EV-96889EA4FDC8	Private test issue 19	Block 19	Development private complaint number 19.	submitted	2026-12-24 23:00:14.666519+00	2026-12-24 23:00:14.666527+00	\N	11	2	
24	EV-D41B47AE3389	Private test issue 20	Block 20	Development private complaint number 20.	in_progress	2026-12-24 23:00:14.689404+00	2026-12-25 13:22:06.232704+00	\N	11	2	
22	EV-D83B78937667	Private test issue 18	Block 18	Development private complaint number 18.	in_progress	2026-12-24 23:00:14.643431+00	2026-12-25 13:22:22.556605+00	\N	11	2	
21	EV-B0A5C32BB7CC	Private test issue 17	Block 17	Development private complaint number 17.	in_progress	2026-12-24 23:00:14.611555+00	2026-12-25 13:26:27.749354+00	\N	11	2	
19	EV-3C7044EF0402	Private test issue 15	Block 15	Development private complaint number 15.	in_progress	2026-12-24 23:00:14.564839+00	2026-12-25 17:04:35.113986+00	\N	11	2	
26	EV-8E485C140DE6	Misue of parking	19 Parklands Park Parking	PLease assist as someone ignore my warning.	in_progress	2026-12-25 17:32:20.802157+00	2026-12-25 17:37:10.487666+00	\N	14	2	
\.


--
-- Data for Name: complaints_complaintupdate; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_complaintupdate (id, message, status, created_at, author_id, complaint_id) FROM stdin;
4	In progress	in_progress	2026-12-25 13:22:06.236503+00	9	24
5	In progrees	in_progress	2026-12-25 13:22:22.55999+00	9	22
6	In progrees	in_progress	2026-12-25 13:22:45.73838+00	9	21
7	In progress	in_progress	2026-12-25 13:26:27.752532+00	9	21
8	Acknowledged	in_progress	2026-12-25 17:04:35.118016+00	9	19
9	This is being looked into	in_progress	2026-12-25 17:37:10.490244+00	12	26
\.


--
-- Data for Name: complaints_directmessage; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_directmessage (id, body, created_at, read_at, recipient_id, sender_id, estate_id) FROM stdin;
33	Pleasure	2026-12-25 15:11:27.306782+00	2026-12-25 15:11:40.783215+00	12	14	2
34	Thank you	2026-12-25 15:11:31.723888+00	2026-12-25 15:11:40.783215+00	12	14	2
32	Hi	2026-12-25 15:10:43.511575+00	2026-12-25 15:11:51.346105+00	12	1	2
35	thank you	2026-12-25 15:11:56.766341+00	2026-12-25 15:12:02.595241+00	1	12	2
36	Pleasure	2026-12-25 15:12:27.890886+00	2026-12-25 15:12:44.791763+00	12	14	2
37	All good thank you	2026-12-25 15:12:33.88903+00	2026-12-25 15:12:44.791763+00	12	14	2
38	This is a long running chat. please open  Please open not from top\r\n\r\nThis is a long running chat. please open  Please open not from top\r\n\r\nThis is a long running chat. please open  Please open not from top	2026-12-25 15:13:26.756352+00	2026-12-25 15:13:40.334137+00	1	14	2
28	Hi Mr. D1, I need assiatnce with The new playground completion is very slow. Thank you.	2026-12-25 15:04:10.494517+00	2026-12-25 15:14:57.06951+00	9	14	2
29	Hi ankitmaskara, nice connecting with you	2026-12-25 15:05:08.684272+00	2026-12-25 15:10:02.624408+00	14	12	2
30	Hi	2026-12-25 15:10:13.322508+00	2026-12-25 15:10:19.833276+00	1	14	2
31	hi	2026-12-25 15:10:29.260926+00	2026-12-25 15:10:42.996935+00	14	1	2
\.


--
-- Data for Name: complaints_estate; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_estate (id, name, description, created_at) FROM stdin;
2	Parklands Citywest	Parklands Citywest	2026-12-24 23:00:07.761952+00
\.


--
-- Data for Name: complaints_estatemembership; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_estatemembership (id, role, status, created_at, updated_at, estate_id, user_id) FROM stdin;
11	director	approved	2026-12-24 23:00:12.077084+00	2026-12-24 23:11:03.68843+00	2	12
12	management	approved	2026-12-24 23:00:14.179468+00	2026-12-24 23:11:03.701297+00	2	13
13	resident	approved	2026-12-24 23:03:49.292853+00	2026-12-24 23:03:49.303459+00	2	1
14	resident	approved	2026-12-25 13:16:26.636742+00	2026-12-25 13:16:26.657207+00	2	14
15	director	approved	2026-12-25 13:20:05.791027+00	2026-12-25 13:20:05.802441+00	2	9
10	resident	approved	2026-12-24 23:00:09.790958+00	2026-12-25 13:24:04.621741+00	2	11
\.


--
-- Data for Name: complaints_notification; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_notification (id, title, message, link, is_read, created_at, recipient_id, estate_id) FROM stdin;
9	Connection accepted	Ankit accepted your connection request.	/messages/3/	t	2026-12-21 09:32:28.451591+00	1	\N
93	Your private case was updated	EV-D41B47AE3389: status changed to In progress; a new message was added.	/complaints/24/	t	2026-12-25 13:22:06.243834+00	11	2
94	Your private case was updated	EV-D83B78937667: status changed to In progress; a new message was added.	/complaints/22/	t	2026-12-25 13:22:22.569513+00	11	2
95	Your private case was updated	EV-B0A5C32BB7CC: status changed to In progress; a new message was added.	/complaints/21/	t	2026-12-25 13:22:45.743215+00	11	2
96	New reaction on your issue	ankitmaskara liked “Community test issue 20”.	/community/#issue-27	t	2026-12-25 13:22:54.046161+00	11	\N
99	New reaction on your issue	ankitmaskara liked “Community test issue 15”.	/community/#issue-22	t	2026-12-25 13:22:58.26032+00	11	\N
102	New reaction on your issue	ankitmaskara liked “Community test issue 7”.	/community/#issue-14	t	2026-12-25 13:23:07.122684+00	11	\N
105	New reaction on your issue	ankitmaskara liked “Community test issue 16”.	/community/#issue-23	t	2026-12-25 13:23:12.515457+00	11	\N
114	New comment on your issue	ankitmaskara commented on “Community test issue 14”.	/community/#issue-21	t	2026-12-25 13:25:56.041965+00	11	\N
29	New connection request	mn sent you a connection request.	/connections/	t	2026-12-21 22:00:36.457762+00	1	\N
117	Your private case was updated	EV-B0A5C32BB7CC: a new message was added.	/complaints/21/	t	2026-12-25 13:26:27.757728+00	11	2
31	New connection request	mn sent you a new connection request.	/connections/	t	2026-12-21 22:01:25.711698+00	1	\N
118	Director updated your issue	Community test issue 20: In progress.	/community/#issue-27	t	2026-12-25 13:26:57.247161+00	11	\N
120	Director updated your issue	Community test issue 17: In progress.	/community/#issue-24	t	2026-12-25 13:27:22.133639+00	11	\N
122	Director updated your issue	Community test issue 18: In progress.	/community/#issue-25	t	2026-12-25 13:27:47.765724+00	11	\N
33	New connection request	Ankit sent you a connection request.	/connections/	t	2026-12-21 22:04:59.664333+00	1	\N
97	New reaction on community issue	ankitmaskara reacted to Community test issue 20.	/community/#issue-27	t	2026-12-25 13:22:54.052201+00	9	2
100	New reaction on community issue	ankitmaskara reacted to Community test issue 15.	/community/#issue-22	t	2026-12-25 13:22:58.266723+00	9	2
103	New reaction on community issue	ankitmaskara reacted to Community test issue 7.	/community/#issue-14	t	2026-12-25 13:23:07.150037+00	9	2
106	New reaction on community issue	ankitmaskara reacted to Community test issue 16.	/community/#issue-23	t	2026-12-25 13:23:12.545834+00	9	2
108	Community issue reported	ankitmaskara reported the post: Community test issue 2.	/community/#issue-9	t	2026-12-25 13:24:53.964337+00	9	2
110	Community issue reported	ankitmaskara reported the post: Community test issue 3.	/community/#issue-10	t	2026-12-25 13:25:05.792836+00	9	2
112	Community issue reported	ankitmaskara reported the post: Community test issue 20.	/community/#issue-27	t	2026-12-25 13:25:11.854526+00	9	2
139	Director updated your issue	Community test issue 18: Closed.	/community/#issue-25	f	2026-12-25 13:55:34.59639+00	11	\N
91	Estate join request	ankitmaskara requested to join Parklands Citywest.	/estate/join-requests/	t	2026-12-25 13:16:26.664933+00	12	2
92	Estate join request	d1 requested to join Parklands Citywest.	/estate/join-requests/	t	2026-12-25 13:20:05.808585+00	12	2
98	New reaction on community issue	ankitmaskara reacted to Community test issue 20.	/community/#issue-27	t	2026-12-25 13:22:54.052222+00	12	2
101	New reaction on community issue	ankitmaskara reacted to Community test issue 15.	/community/#issue-22	t	2026-12-25 13:22:58.266768+00	12	2
104	New reaction on community issue	ankitmaskara reacted to Community test issue 7.	/community/#issue-14	t	2026-12-25 13:23:07.150069+00	12	2
135	New community issue	The new playground completion is very slow was posted in New construction area.	/community/#issue-28	t	2026-12-25 13:55:21.005775+00	9	2
137	New reaction on community issue	ankitmaskara reacted to The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 13:55:26.770375+00	9	2
59	New connection request	d1 sent you a connection request.	/connections/	t	2026-12-22 13:03:16.884364+00	6	\N
60	Connection accepted	srguptajyoti@gmail.com accepted your connection request.	/messages/6/	t	2026-12-22 13:13:31.424627+00	9	\N
124	New comment on your issue	ankitmaskara commented on “Community test issue 12”.	/community/#issue-19	f	2026-12-25 13:29:37.948506+00	11	\N
127	Your issue was shared	ankitmaskara shared “Community test issue 14”.	/community/#issue-21	f	2026-12-25 13:37:16.346264+00	11	\N
130	Your issue was shared	ankitmaskara shared “Community test issue 14”.	/community/#issue-21	f	2026-12-25 13:37:24.831176+00	11	\N
74	Connection request declined	R1 declined your connection request.	/residents/	t	2026-12-22 22:52:44.925104+00	10	\N
76	Connection accepted	R1 accepted your connection request.	/messages/5/	t	2026-12-22 22:53:03.641054+00	10	\N
77	New connection request	d1 sent you a connection request.	/connections/	t	2026-12-22 22:54:09.479757+00	10	\N
78	Connection accepted	D2 accepted your connection request.	/messages/10/	t	2026-12-22 22:54:22.312867+00	9	\N
115	New comment on community issue	ankitmaskara commented on Community test issue 14.	/community/#issue-21	t	2026-12-25 13:25:56.047678+00	9	2
125	New comment on community issue	ankitmaskara commented on Community test issue 12.	/community/#issue-19	t	2026-12-25 13:29:37.95559+00	9	2
128	Community issue shared	ankitmaskara shared Community test issue 14.	/community/#issue-21	t	2026-12-25 13:37:16.353738+00	9	2
131	Community issue shared	ankitmaskara shared Community test issue 14.	/community/#issue-21	t	2026-12-25 13:37:24.838732+00	9	2
133	New connection request	ankitmaskara sent you a connection request.	/connections/	t	2026-12-25 13:50:00.281346+00	9	\N
134	Connection accepted	d1 accepted your connection request.	/messages/9/	t	2026-12-25 13:52:48.350937+00	14	\N
107	New reaction on community issue	ankitmaskara reacted to Community test issue 16.	/community/#issue-23	t	2026-12-25 13:23:12.545866+00	12	2
109	Community issue reported	ankitmaskara reported the post: Community test issue 2.	/community/#issue-9	t	2026-12-25 13:24:53.964365+00	12	2
111	Community issue reported	ankitmaskara reported the post: Community test issue 3.	/community/#issue-10	t	2026-12-25 13:25:05.792859+00	12	2
86	Director updated your issue	community issue 2: In progress.	/community/#issue-7	t	2026-12-23 10:15:30.03991+00	1	\N
113	Community issue reported	ankitmaskara reported the post: Community test issue 20.	/community/#issue-27	t	2026-12-25 13:25:11.854547+00	12	2
116	New comment on community issue	ankitmaskara commented on Community test issue 14.	/community/#issue-21	t	2026-12-25 13:25:56.047697+00	12	2
119	Community issue updated	Community test issue 20 was updated to In progress.	/community/#issue-27	t	2026-12-25 13:26:57.25944+00	12	2
121	Community issue updated	Community test issue 17 was updated to In progress.	/community/#issue-24	t	2026-12-25 13:27:22.14288+00	12	2
123	Community issue updated	Community test issue 18 was updated to In progress.	/community/#issue-25	t	2026-12-25 13:27:47.773861+00	12	2
136	New community issue	The new playground completion is very slow was posted in New construction area.	/community/#issue-28	t	2026-12-25 13:55:21.005799+00	12	2
138	New reaction on community issue	ankitmaskara reacted to The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 13:55:26.77039+00	12	2
140	Community issue updated	Community test issue 18 was updated to Closed.	/community/#issue-25	t	2026-12-25 13:55:34.601531+00	12	2
141	New connection request	jgupta sent you a connection request.	/connections/	t	2026-12-25 13:59:47.249151+00	12	\N
126	New comment on community issue	ankitmaskara commented on Community test issue 12.	/community/#issue-19	t	2026-12-25 13:29:37.955732+00	12	2
129	Community issue shared	ankitmaskara shared Community test issue 14.	/community/#issue-21	t	2026-12-25 13:37:16.353759+00	12	2
132	Community issue shared	ankitmaskara shared Community test issue 14.	/community/#issue-21	t	2026-12-25 13:37:24.838756+00	12	2
90	Estate join request	jgupta requested to join Development Estate.	/estate/join-requests/	t	2026-12-24 23:03:49.309715+00	12	2
143	New connection request	ankitmaskara sent you a connection request.	/connections/	t	2026-12-25 14:01:42.430314+00	12	\N
144	Connection accepted	devdirector accepted your connection request.	/messages/12/	t	2026-12-25 14:04:23.436165+00	14	\N
148	Your issue was shared	jgupta shared “Community test issue 20”.	/community/#issue-27	f	2026-12-25 14:05:35.84923+00	11	\N
142	Connection accepted	devdirector accepted your connection request.	/messages/12/	t	2026-12-25 14:01:09.446424+00	1	\N
152	Your issue was shared	jgupta shared “Community test issue 20”.	/community/#issue-27	f	2026-12-25 14:25:01.186654+00	11	\N
145	Your issue was shared	jgupta shared “The new playground completion is very slow”.	/community/#issue-28	t	2026-12-25 14:05:27.066233+00	14	\N
151	New connection request	jgupta sent you a connection request.	/connections/	t	2026-12-25 14:08:37.584314+00	14	\N
147	Community issue shared	jgupta shared The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:05:27.07239+00	12	2
155	Connection accepted	ankitmaskara accepted your connection request.	/messages/14/	t	2026-12-25 14:30:03.47729+00	1	\N
146	Community issue shared	jgupta shared The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:05:27.072374+00	9	2
149	Community issue shared	jgupta shared Community test issue 20.	/community/#issue-27	t	2026-12-25 14:05:35.855835+00	9	2
153	Community issue shared	jgupta shared Community test issue 20.	/community/#issue-27	t	2026-12-25 14:25:01.192966+00	9	2
156	New reaction on community issue	ankitmaskara reacted to The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:32:02.406228+00	9	2
159	New comment on community issue	jgupta commented on The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:35:16.302392+00	9	2
158	New comment on your issue	jgupta commented on “The new playground completion is very slow”.	/community/#issue-28	t	2026-12-25 14:35:16.295369+00	14	\N
150	Community issue shared	jgupta shared Community test issue 20.	/community/#issue-27	t	2026-12-25 14:05:35.855855+00	12	2
154	Community issue shared	jgupta shared Community test issue 20.	/community/#issue-27	t	2026-12-25 14:25:01.192987+00	12	2
157	New reaction on community issue	ankitmaskara reacted to The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:32:02.406254+00	12	2
160	New comment on community issue	jgupta commented on The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:35:16.302407+00	12	2
162	Community issue shared	ankitmaskara shared The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:35:40.624262+00	12	2
164	New comment on community issue	ankitmaskara commented on The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:41:38.549224+00	12	2
166	New comment on community issue	ankitmaskara commented on The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:42:57.951146+00	12	2
168	Community issue shared	ankitmaskara shared The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:44:21.436908+00	12	2
170	Community issue reported	ankitmaskara reported the post: The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:44:33.730475+00	12	2
171	New message from jgupta	jgupta sent you a private message.	/messages/1/	t	2026-12-25 14:50:13.68435+00	14	\N
161	Community issue shared	ankitmaskara shared The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:35:40.624225+00	9	2
163	New comment on community issue	ankitmaskara commented on The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:41:38.549203+00	9	2
165	New comment on community issue	ankitmaskara commented on The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:42:57.951131+00	9	2
167	Community issue shared	ankitmaskara shared The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:44:21.436886+00	9	2
169	Community issue reported	ankitmaskara reported the post: The new playground completion is very slow.	/community/#issue-28	t	2026-12-25 14:44:33.730458+00	9	2
172	New message from ankitmaskara	ankitmaskara sent you a private message.	/messages/14/	t	2026-12-25 14:55:16.768002+00	1	\N
173	New message from jgupta	jgupta sent you a private message.	/messages/1/	t	2026-12-25 14:57:35.381935+00	12	\N
174	New message from ankitmaskara	ankitmaskara sent you a private message.	/messages/14/	t	2026-12-25 14:59:35.048501+00	12	\N
175	New message from ankitmaskara	ankitmaskara sent you a private message.	/messages/14/	t	2026-12-25 15:04:10.499913+00	9	\N
177	Community issue reported	ankitmaskara reported the post: Community test issue 19.	/community/#issue-26	t	2026-12-25 15:08:34.547066+00	9	2
178	Community issue reported	ankitmaskara reported the post: Community test issue 19.	/community/#issue-26	t	2026-12-25 15:08:34.5471+00	12	2
179	New message from ankitmaskara	ankitmaskara sent you a private message.	/messages/14/	t	2026-12-25 15:10:13.326722+00	1	\N
176	New message from devdirector	devdirector sent you a private message.	/messages/12/	t	2026-12-25 15:05:08.687449+00	14	\N
180	New message from jgupta	jgupta sent you a private message.	/messages/1/	t	2026-12-25 15:10:29.264903+00	14	\N
181	New message from jgupta	jgupta sent you a private message.	/messages/1/	t	2026-12-25 15:10:43.515703+00	12	\N
182	New message from ankitmaskara	ankitmaskara sent you a private message.	/messages/14/	t	2026-12-25 15:11:27.311197+00	12	\N
183	New message from ankitmaskara	ankitmaskara sent you a private message.	/messages/14/	t	2026-12-25 15:11:31.727612+00	12	\N
185	New message from ankitmaskara	ankitmaskara sent you a private message.	/messages/14/	t	2026-12-25 15:12:27.894875+00	12	\N
186	New message from ankitmaskara	ankitmaskara sent you a private message.	/messages/14/	t	2026-12-25 15:12:33.893171+00	12	\N
189	New community issue	Playground completion is very slow was posted in New construction area.	/community/#issue-29	t	2026-12-25 16:27:06.22278+00	12	2
193	New reaction on community issue	ankitmaskara reacted to Playground completion is very slow.	/community/#issue-29	t	2026-12-25 16:36:10.298743+00	12	2
195	New comment on community issue	ankitmaskara commented on Playground completion is very slow.	/community/#issue-29	t	2026-12-25 16:36:28.885316+00	12	2
197	Community issue shared	ankitmaskara shared Playground completion is very slow.	/community/#issue-29	t	2026-12-25 16:36:34.585794+00	12	2
190	Director updated your issue	Playground completion is very slow: In progress.	/community/#issue-29	t	2026-12-25 16:30:35.778085+00	14	\N
188	New community issue	Playground completion is very slow was posted in New construction area.	/community/#issue-29	t	2026-12-25 16:27:06.222761+00	9	2
191	Community issue updated	Playground completion is very slow was updated to In progress.	/community/#issue-29	t	2026-12-25 16:30:35.804922+00	9	2
192	New reaction on community issue	ankitmaskara reacted to Playground completion is very slow.	/community/#issue-29	t	2026-12-25 16:36:10.298711+00	9	2
194	New comment on community issue	ankitmaskara commented on Playground completion is very slow.	/community/#issue-29	t	2026-12-25 16:36:28.885287+00	9	2
196	Community issue shared	ankitmaskara shared Playground completion is very slow.	/community/#issue-29	t	2026-12-25 16:36:34.585771+00	9	2
199	Community issue reported	jgupta reported the post: Community test issue 17.	/community/#issue-24	t	2026-12-25 16:37:16.400218+00	12	2
184	New message from devdirector	devdirector sent you a private message.	/messages/12/	t	2026-12-25 15:11:56.769936+00	1	\N
187	New message from ankitmaskara	ankitmaskara sent you a private message.	/messages/14/	t	2026-12-25 15:13:26.76016+00	1	\N
198	Community issue reported	jgupta reported the post: Community test issue 17.	/community/#issue-24	t	2026-12-25 16:37:16.400196+00	9	2
201	Community issue reported	ankitmaskara reported the post: Community test issue 18.	/community/#issue-25	t	2026-12-25 16:38:12.789782+00	12	2
200	Community issue reported	ankitmaskara reported the post: Community test issue 18.	/community/#issue-25	t	2026-12-25 16:38:12.789752+00	9	2
202	Director updated your issue	Community test issue 16: In progress.	/community/#issue-23	f	2026-12-25 16:53:37.462442+00	11	\N
203	Community issue updated	Community test issue 16 was updated to In progress.	/community/#issue-23	t	2026-12-25 16:53:37.473468+00	12	2
204	Director updated your issue	Community test issue 19: In progress.	/community/#issue-26	f	2026-12-25 17:00:12.958972+00	11	\N
208	Your private case was updated	EV-3C7044EF0402: status changed to In progress; a new message was added.	/complaints/19/	f	2026-12-25 17:04:35.124812+00	11	2
209	Director updated your issue	Community test issue 15: In progress.	/community/#issue-22	f	2026-12-25 17:05:08.324965+00	11	\N
205	Community issue updated	Community test issue 19 was updated to In progress.	/community/#issue-26	t	2026-12-25 17:00:12.969285+00	12	2
207	New community issue	jn was posted in lij.	/community/#issue-30	t	2026-12-25 17:01:03.164455+00	12	2
210	Community issue updated	Community test issue 15 was updated to In progress.	/community/#issue-22	t	2026-12-25 17:05:08.332674+00	12	2
213	Director updated your issue	Community test issue 5: In progress.	/community/#issue-12	f	2026-12-25 17:10:46.841609+00	11	\N
217	Director updated your issue	Playground completion very slow: In progress.	/community/#issue-31	t	2026-12-25 17:16:26.813746+00	14	\N
212	New community issue	Playground completion very slow was posted in New construction area.	/community/#issue-31	t	2026-12-25 17:08:24.108002+00	12	2
214	Community issue updated	Community test issue 5 was updated to In progress.	/community/#issue-12	t	2026-12-25 17:10:46.84867+00	12	2
216	New private case	EV-126DE3553933: a new Misue of parking case needs review.	/staff/cases/25/	t	2026-12-25 17:15:05.772569+00	12	2
220	New community issue	Someone's dog's regularly poos outisde my house was posted in Parklands park.	/community/#issue-32	t	2026-12-25 17:20:18.715778+00	12	2
222	New community issue	The streetlight outside my house does not work - 25 was posted in Parklands Park.	/community/#issue-33	t	2026-12-25 17:21:40.154006+00	12	2
206	New community issue	jn was posted in lij.	/community/#issue-30	t	2026-12-25 17:01:03.164439+00	9	2
211	New community issue	Playground completion very slow was posted in New construction area.	/community/#issue-31	t	2026-12-25 17:08:24.107986+00	9	2
215	New private case	EV-126DE3553933: a new Misue of parking case needs review.	/staff/cases/25/	t	2026-12-25 17:15:05.772551+00	9	2
218	Community issue updated	Playground completion very slow was updated to In progress.	/community/#issue-31	t	2026-12-25 17:16:26.820052+00	9	2
219	New community issue	Someone's dog's regularly poos outisde my house was posted in Parklands park.	/community/#issue-32	t	2026-12-25 17:20:18.715751+00	9	2
221	New community issue	The streetlight outside my house does not work - 25 was posted in Parklands Park.	/community/#issue-33	t	2026-12-25 17:21:40.153982+00	9	2
227	Your private case was updated	EV-8E485C140DE6: status changed to In progress; a new message was added.	/complaints/26/	t	2026-12-25 17:37:10.494322+00	14	2
224	New community issue	Streetlight not working was posted in Parklands Park.	/community/#issue-34	t	2026-12-25 17:31:07.277782+00	12	2
226	New private case	EV-8E485C140DE6: a new Misue of parking case needs review.	/staff/cases/26/	t	2026-12-25 17:32:20.809583+00	12	2
223	New community issue	Streetlight not working was posted in Parklands Park.	/community/#issue-34	t	2026-12-25 17:31:07.277756+00	9	2
225	New private case	EV-8E485C140DE6: a new Misue of parking case needs review.	/staff/cases/26/	t	2026-12-25 17:32:20.809558+00	9	2
229	New reaction on community issue	devdirector reacted to Streetlight not working - updated.	/community/#issue-34	f	2026-12-25 18:09:03.061939+00	9	2
228	New reaction on your issue	devdirector liked “Streetlight not working - updated”.	/community/#issue-34	t	2026-12-25 18:09:03.010884+00	14	\N
\.


--
-- Data for Name: complaints_passwordresetotp; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_passwordresetotp (id, code_hash, expires_at, attempts, used_at, created_at, user_id) FROM stdin;
3	pbkdf2_sha256$1000000$4mZ02LZ3w9OX4OABDDDvgF$BE/92+NgyftwUtfMeXGaE9elAuWBJy/K5VBZICBiHB0=	2026-12-21 11:04:22.595043+00	0	2026-12-21 10:54:55.105973+00	2026-12-21 10:54:22.595785+00	1
6	pbkdf2_sha256$1000000$QdrxOBCSGZeDxb1NVZkdL3$2u0B5UKphUHpmjSvxHsFyy7GUDl+JRlZFxOl5ThYH2o=	2026-12-25 13:08:39.552437+00	0	\N	2026-12-25 12:58:39.552852+00	1
\.


--
-- Data for Name: complaints_registrationemailverification; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_registrationemailverification (id, email, code_hash, expires_at, verified_at, attempts, created_at) FROM stdin;
5	estatevoice.community@gmail.com	pbkdf2_sha256$1000000$IqbdFIFieE6buJwDAeHFTX$UYwvUUQwjG90Nor5LHUhtZe5CT45fEtYQHmTbvbLKjI=	2026-12-24 23:25:03.557058+00	2026-12-24 23:15:22.964199+00	0	2026-12-23 17:11:00.646187+00
7	ewewe@ghgjtrr.com	pbkdf2_sha256$1000000$4LO6b6eeOCoIwP28d9fQkX$f6q3RRdzATui6oorQMD456Wa29eF088bWmly0oR9wpI=	2026-12-25 13:16:57.358208+00	\N	0	2026-12-25 13:06:57.365081+00
\.


--
-- Data for Name: complaints_residentconnection; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_residentconnection (id, status, created_at, updated_at, recipient_id, sender_id, estate_id) FROM stdin;
7	accepted	2026-12-25 13:50:00.270262+00	2026-12-25 13:52:48.346623+00	9	14	2
8	accepted	2026-12-25 13:59:47.245205+00	2026-12-25 14:01:09.438519+00	12	1	2
9	accepted	2026-12-25 14:01:42.425993+00	2026-12-25 14:04:23.430485+00	12	14	2
10	accepted	2026-12-25 14:08:37.580958+00	2026-12-25 14:30:03.469963+00	14	1	2
\.


--
-- Data for Name: complaints_residentprofile; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_residentprofile (id, house_number, user_id, house_lane, privacy_consent_at, privacy_notice_version, requested_role) FROM stdin;
1	19	1	parkland_park	2026-12-21 09:19:13.297764+00	v1	resident
9	53	9	parkland_park	2026-12-22 12:42:47.542479+00	v1	director
6	17	6	parkland_park	2026-12-22 11:44:49.967117+00	v1	resident
10	13	10	parkland_park	2026-12-22 22:36:23.494257+00	v1	director
11	1	11	parklands_park	\N		resident
12	2	12	parklands_park	\N		director
13	3	13	parklands_park	\N		management
14	19	14	parklands_park	2026-12-25 13:13:44.263952+00	v1	resident
\.


--
-- Data for Name: complaints_securityratelimit; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.complaints_securityratelimit (id, key, window_started_at, attempts, updated_at) FROM stdin;
17	33520bf415eb9515241bf196560c14a0cf77ec8bde6558b6d663b4036e54646c	2026-12-25 13:06:55.47298+00	1	2026-12-25 13:06:55.493682+00
1	41c9f2f2a5098122649a24cb49f1056760fdd22a2bfde83c1513deeea07b34b3	2026-12-25 13:06:10.818526+00	3	2026-12-25 13:07:42.75408+00
5	f91143ee60e8ea647d68ed768c29b65418734902b1a69a1fba82ee29634ad6f4	2026-12-23 17:22:33.929594+00	1	2026-12-23 17:22:34.029596+00
16	38d011fc8b0c4c7df923f33d20faaf0dda37217696733fc053a91eac360a4dc5	2026-12-25 13:06:10.818526+00	2	2026-12-25 13:07:42.765813+00
3	9211596d2bfc6f442bb67c945aae4dc2e27ba0c4f9af336f2fa0446a20576284	2026-12-25 13:07:54.39529+00	2	2026-12-25 13:08:16.844193+00
18	95eec6642df2a523f860378eda9d8eb4a0d350fa78ebc1a6bd12da015ca0c77a	2026-12-25 13:07:54.39529+00	2	2026-12-25 13:08:16.856364+00
7	a52adff9999832a36c6acbe20af8c105f7987bc3c97d7e8dd35b6c01030fdc0f	2026-12-25 16:37:16.357268+00	1	2026-12-25 16:37:16.364999+00
38	99140a3418eb71b383f05e9af95bf2e3491808f8b203b8736496fab63df485d6	2026-12-25 15:11:56.742811+00	1	2026-12-25 15:11:56.760271+00
2	0d4173cbdd2c2d9a340b86ea7a4d616ab3ad48ad49d06defa494130836cf7549	2026-12-24 23:15:01.258243+00	1	2026-12-24 23:15:01.282593+00
4	8ce52be27a8fa474c409879cc75720aeef76edea586b9f49ba098e3068aaaf29	2026-12-24 23:15:20.73197+00	1	2026-12-24 23:15:20.747503+00
28	09072e255001bfcb5a2ad22163f48e21dee8509e7184fc001df63515a71ea30d	2026-12-25 13:50:00.247212+00	4	2026-12-25 14:08:37.561127+00
10	805009a97f83334ca24bb84f572400a8c67718dd2209a751f2307a1396f86674	2026-12-24 23:17:15.149041+00	1	2026-12-24 23:17:15.156948+00
11	64a023477b39c43a933c5b2704a9f42caa9e0ddb29a36ecea814a88367dad374	2026-12-24 23:17:15.149041+00	1	2026-12-24 23:17:15.169817+00
33	4b73366da3a3b22c2a87c0545dbcbc0f35c2aeaa37f03fc83001af63c569f438	2026-12-25 13:59:47.211482+00	2	2026-12-25 14:08:37.570048+00
13	dfdfe826be4eea2814d9030d53a4205709e7c81688b21c15fdb8a541daaaae3e	2026-12-25 18:03:55.178921+00	5	2026-12-25 18:04:32.193774+00
19	5dca7575e4499ba57f3f80e20d187f84c8afbc60868786f1d3e52ad65606a61f	2026-12-25 13:12:42.668621+00	3	2026-12-25 13:13:21.115387+00
9	8e8bf6f091134477b506de555a721f9f048bdd969b243639a3f60f8458141fcb	2026-12-25 12:58:37.7263+00	1	2026-12-25 12:58:37.736485+00
20	db5d22240a8b48ede8ff19d453987c75332506b91829cd93595570973bebdcf0	2026-12-25 13:12:42.668621+00	3	2026-12-25 13:13:21.127256+00
14	9b7df68242e209f3f727d13fc977bfc54aa76e82de68d86b65c954640242727e	2026-12-25 13:00:30.455189+00	1	2026-12-25 13:00:30.466794+00
8	c0356b825c04519242a0733c34b8a7b6d3d95c85201ee16d4756ba1ff9d0d724	2026-12-25 12:56:46.15319+00	3	2026-12-25 13:00:49.488783+00
12	b6f34cbbca991a097d281d4c4ba993be299250a004e112e431a6d5be1cf8feec	2026-12-25 12:56:46.15319+00	2	2026-12-25 13:00:49.49499+00
15	ef232bfd19b80cc3569e95f91b45d7c60a9acc90ef5ffb8f3d9dd24dd3f5b1b9	2026-12-25 13:01:28.56189+00	2	2026-12-25 13:06:02.85007+00
30	c887abccb65dc91ae3a9ee7d139925635e5d1897f30b33ff904cf8cd5e61bb4d	2026-12-25 18:03:55.178921+00	5	2026-12-25 18:04:32.28434+00
37	e145f49f1c65ec1c34215ec3300ed6c514fe2d84204285785e95705963b6bf87	2026-12-25 14:25:01.15155+00	1	2026-12-25 14:25:01.170559+00
31	491d0445902420db89fd78b21b47c91fc60853a7d8c8c1d0812ccb2ab718bb78	2026-12-25 17:31:07.242368+00	1	2026-12-25 17:31:07.248757+00
29	c0f87dea7fd844bb7ac36cd5fa3598a684fd28708ca662bf95c9b8dd3686f03b	2026-12-25 13:50:00.247212+00	2	2026-12-25 14:01:42.410839+00
32	059823c4ebdb779d12137877c5c822060052772c405dab544dcf8a59b802e698	2026-12-25 17:31:07.242368+00	1	2026-12-25 17:31:07.261917+00
40	fffe2ec859a2bd1ad6cfea004398880a68e9ae43e81cb75325d6b2f3ae490eca	2026-12-25 17:15:05.746087+00	2	2026-12-25 17:32:20.7878+00
21	984212ed38ed0396c1697cdbbd66478aa0159b4485cb5bfe1f19ae89bb2306be	2026-12-25 18:09:02.962727+00	1	2026-12-25 18:09:02.968061+00
41	ccf229aa553311ab7139428b113852a08c2ca874a0071dcbf28a7d231374c1a9	2026-12-25 17:15:05.746087+00	2	2026-12-25 17:32:20.796964+00
42	3b989b2f145c16f6cb90958a9e6818c8764d23e35d18f637573b280706dd3a1f	2026-12-25 18:09:02.962727+00	1	2026-12-25 18:09:02.985017+00
6	3366c8257f0e85b7bcea1502250de1ffd5061d306917af8ec8f44b290453c4f2	2026-12-25 18:26:39.414723+00	1	2026-12-25 18:26:39.41938+00
34	b1e5f5a40052cadc0add55cddea9fe1f48b543219be17d16dac2d387a48d5e55	2026-12-25 15:12:27.841293+00	3	2026-12-25 15:13:26.736867+00
35	39ac3d20a1a11e553b5d84854296ab638e4a4cc219b137d94e844cb6f8fe7a4a	2026-12-25 15:12:27.841293+00	3	2026-12-25 15:13:26.749772+00
23	f6504081a4756ef4e5d3d840d414e888710d5a9994ff67eeefb43ee9fdd0823c	2026-12-25 18:26:39.414723+00	1	2026-12-25 18:26:39.428373+00
22	f9740dc398fa65cd8ddc59b731051ed5d6a6f839e6585dcc4b4b1b3c7869173c	2026-12-25 16:36:10.217982+00	1	2026-12-25 16:36:10.234431+00
24	e7e2ac33db10de80af3634ddade91641bded81f324faba0e129ecef0d452b7ff	2026-12-25 16:36:28.849245+00	1	2026-12-25 16:36:28.854031+00
36	3aaf8ed312ca008c3aed37631d02c48d3dded151def20dc4a1aa895e8d2dc748	2026-12-25 15:10:29.236418+00	2	2026-12-25 15:10:43.504659+00
39	ba9f245af33c39bef0c40a22d983acca456a4d934697a9ab1eeb4b5aabfff179	2026-12-25 14:35:16.261952+00	1	2026-12-25 14:35:16.282342+00
25	c20d7c4ccec8e295c4a7330f6c2114b802e382c1bc2d43da02cffc903a8ab12e	2026-12-25 16:36:28.849245+00	1	2026-12-25 16:36:28.865642+00
26	f325a56a990c1d4edfaa68331572cac7251a525a6ef34b14faa0fd69eee1d8ce	2026-12-25 16:36:34.555444+00	1	2026-12-25 16:36:34.559925+00
27	c06a509fb4876898afade4887b6eceab65a10afc57fe5e3f854f28eea188f214	2026-12-25 16:36:34.555444+00	1	2026-12-25 16:36:34.569248+00
\.


--
-- Data for Name: django_admin_log; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.django_admin_log (id, action_time, object_id, object_repr, action_flag, change_message, content_type_id, user_id) FROM stdin;
1	2026-12-22 12:28:10.65699+00	4	AM@@	3		4	1
2	2026-12-22 12:28:43.096893+00	2	CommunityComment object (2)	3		8	1
3	2026-12-22 12:29:00.459359+00	1	CommunityComment object (1)	3		8	1
4	2026-12-22 12:29:22.501733+00	2	I hate chukapalli	3		7	1
5	2026-12-22 12:29:39.502496+00	3	Remove the car from my parking	3		7	1
6	2026-12-22 12:29:54.461467+00	3	Ankit	3		4	1
7	2026-12-22 12:30:14.418806+00	1	I dont like balck dogs	3		7	1
8	2026-12-22 12:30:28.553514+00	2	Damon	3		4	1
9	2026-12-22 12:31:58.576615+00	1	EstateMembership object (1)	2	[{"changed": {"fields": ["Role"]}}]	18	1
10	2026-12-22 12:32:49.162856+00	7	SR	3		4	1
11	2026-12-22 12:41:40.359158+00	8	d1	3		4	1
12	2026-12-22 22:47:29.51259+00	10	R1	2	[{"changed": {"fields": ["Username"]}}]	4	1
13	2026-12-22 22:48:08.417822+00	10	D2	2	[{"changed": {"fields": ["Username"]}}]	4	1
14	2026-12-22 22:48:32.292625+00	5	R1	2	[{"changed": {"fields": ["Username"]}}]	4	1
15	2026-12-22 22:48:34.281517+00	5	EstateMembership object (5)	2	[]	18	1
16	2026-12-24 23:13:47.844971+00	1	Parkland City West	2	[{"changed": {"fields": ["Name", "Description"]}}]	17	1
17	2026-12-24 23:14:19.697223+00	2	Parklands Citywest	2	[{"changed": {"fields": ["Name", "Description"]}}]	17	1
18	2026-12-24 23:21:03.690466+00	1	EV-474147C7B61F: I am a very Private person	3		9	1
19	2026-12-24 23:21:19.328025+00	2	EV-C5FCBC3ADD28: My neighbor annoying me	3		9	1
20	2026-12-24 23:21:31.463162+00	3	EV-BCF0CFFD5A5A: My neighbor annoying me	3		9	1
21	2026-12-24 23:21:45.771388+00	4	I dont like the cold wind outside	3		7	1
22	2026-12-24 23:21:57.160855+00	4	EV-FA10833A25D2: Private issue 3	3		9	1
23	2026-12-24 23:22:12.555912+00	5	Someone misuses my parking	3		7	1
24	2026-12-24 23:22:27.684394+00	6	Community issue added	3		7	1
25	2026-12-24 23:22:43.947091+00	7	community issue two	3		7	1
26	2026-12-24 23:22:56.960818+00	1	Parkland City West	3		17	1
27	2026-12-25 12:56:19.570511+00	5	R1	3		4	1
28	2026-12-25 13:24:04.624374+00	10	EstateMembership object (10)	2	[]	18	1
29	2026-12-25 13:24:48.04593+00	11	devresident	2	[{"changed": {"fields": ["password"]}}]	4	1
30	2026-12-25 13:53:51.188644+00	12	devdirector	2	[{"changed": {"fields": ["password"]}}]	4	1
31	2026-12-25 18:05:12.285829+00	9	d1	2	[{"changed": {"fields": ["password"]}}]	4	1
\.


--
-- Data for Name: django_content_type; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.django_content_type (id, app_label, model) FROM stdin;
1	admin	logentry
2	auth	permission
3	auth	group
4	auth	user
5	contenttypes	contenttype
6	sessions	session
7	complaints	communityissue
8	complaints	communitycomment
9	complaints	complaint
10	complaints	complaintupdate
11	complaints	communityreaction
12	complaints	notification
13	complaints	communityreport
14	complaints	communityissueupdate
15	complaints	directmessage
16	complaints	residentconnection
17	complaints	estate
18	complaints	estatemembership
19	complaints	residentprofile
20	complaints	passwordresetotp
21	complaints	registrationemailverification
22	complaints	securityratelimit
\.


--
-- Data for Name: django_migrations; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.django_migrations (id, app, name, applied) FROM stdin;
1	contenttypes	0001_initial	2026-12-21 09:18:04.415792+00
2	auth	0001_initial	2026-12-21 09:18:04.519716+00
3	admin	0001_initial	2026-12-21 09:18:04.537565+00
4	admin	0002_logentry_remove_auto_add	2026-12-21 09:18:04.544682+00
5	admin	0003_logentry_add_action_flag_choices	2026-12-21 09:18:04.591779+00
6	contenttypes	0002_remove_content_type_name	2026-12-21 09:18:04.687557+00
7	auth	0002_alter_permission_name_max_length	2026-12-21 09:18:04.697202+00
8	auth	0003_alter_user_email_max_length	2026-12-21 09:18:04.706167+00
9	auth	0004_alter_user_username_opts	2026-12-21 09:18:04.787451+00
10	auth	0005_alter_user_last_login_null	2026-12-21 09:18:04.798314+00
11	auth	0006_require_contenttypes_0002	2026-12-21 09:18:04.801187+00
12	auth	0007_alter_validators_add_error_messages	2026-12-21 09:18:04.808374+00
13	auth	0008_alter_user_username_max_length	2026-12-21 09:18:04.89301+00
14	auth	0009_alter_user_last_name_max_length	2026-12-21 09:18:04.903568+00
15	auth	0010_alter_group_name_max_length	2026-12-21 09:18:04.989533+00
16	auth	0011_update_proxy_permissions	2026-12-21 09:18:04.997243+00
17	auth	0012_alter_user_first_name_max_length	2026-12-21 09:18:05.007799+00
18	complaints	0001_initial	2026-12-21 09:18:05.21482+00
19	complaints	0002_communityissue_raised_by_communityissue_show_author	2026-12-21 09:18:05.400224+00
20	complaints	0003_communityissue_share_count_communityreaction	2026-12-21 09:18:05.511981+00
21	complaints	0004_notification_communityreport	2026-12-21 09:18:05.704235+00
22	complaints	0005_communityissue_assigned_to_communityissue_closed_at_and_more	2026-12-21 09:18:06.010435+00
23	complaints	0006_directmessage_residentconnection	2026-12-21 09:18:06.207474+00
24	complaints	0007_estate_communityissue_estate_complaint_estate_and_more	2026-12-21 09:18:06.819331+00
25	complaints	0008_communityissue_image	2026-12-21 09:18:06.914654+00
26	complaints	0009_residentprofile	2026-12-21 09:18:07.008741+00
27	complaints	0010_residentprofile_house_lane	2026-12-21 09:18:07.191055+00
28	complaints	0011_residentprofile_privacy_consent_at_and_more	2026-12-21 09:18:07.395469+00
29	sessions	0001_initial	2026-12-21 09:18:07.407697+00
30	complaints	0012_alter_estatemembership_role	2026-12-21 10:07:33.953472+00
31	complaints	0013_passwordresetotp	2026-12-21 10:46:50.966658+00
32	complaints	0014_communityissue_feed_index	2026-12-21 11:12:47.202811+00
33	complaints	0015_rename_community_feed_idx_complaints__estate__fdcbe8_idx	2026-12-21 23:07:46.095841+00
34	complaints	0016_management_role_and_requested_role	2026-12-22 11:48:57.984552+00
35	complaints	0017_registrationemailverification	2026-12-22 11:48:58.018469+00
36	complaints	0018_communityissueupdate_activity_type	2026-12-23 10:01:09.982652+00
37	complaints	0019_alter_residentprofile_house_lane_choices	2026-12-23 16:53:12.777735+00
38	complaints	0020_residentprofile_unique_house_address	2026-12-23 17:05:06.930969+00
39	complaints	0021_securityratelimit	2026-12-23 17:05:06.960568+00
40	complaints	0022_complaint_communityissue_assigned_to_service	2026-12-25 18:02:59.092973+00
\.


--
-- Data for Name: django_session; Type: TABLE DATA; Schema: public; Owner: neondb_owner
--

COPY public.django_session (session_key, session_data, expire_date) FROM stdin;
uv827z9645osfw52byeopcuohp9ipzje	.eJxVjDsOwjAQBe_iGln-fyjpOYO13nVwANlSnFSIu0OkFNC-mXkvlmBba9pGWdJM7MykZKffMQM-StsJ3aHdOsfe1mXOfFf4QQe_dirPy-H-HVQY9VtbFB5AkxXZGQKMmnQwAgNOGo13MjjyRdiglA05UwxGS6WiNhCnkj17fwABFzep:1xh5IC:nOb1bgMMsB22uSsC6mUE30tTzQnOnjFJ-VU28z2NVoM	2027-01-08 13:25:08.655798+00
ursocaw1j5kr80o5j81ylc6aq55o21vn	.eJxVjr0OwjAQg98lM4quvfQnjOw8Q3RJDC2gVmpSFsS7k6IOIG_2Z8sv5WTNg1sTFjdGdVSVOvx6XsId0xbEm0zXWYd5ysvo9YboPU36PEc8Tjv7NzBIGkq7JcOt79lEQl0FExvQBURkDMVevPfgos6SZUOBgaqxhQ_MFk3XllEJeXzCIWXJ-J6t3x-r8D7L:1xh6zY:Sy4RaOSbK2G411ICSZdfvokBt7IzJoF6ZJidL-rWQ-M	2027-01-08 15:14:00.390078+00
n6pin1lyk5cdubyjs4gotnkul8z9jnl6	.eJxVjsEOwiAQRP-FsyGwtFQ8evcbyLK72Kppk0K9GP_d1vSg13kzL_NSEZfax6XIHAdWJ2VBHX7DhHSXcSN8w_E6aZrGOg9JbxW906IvE8vjvHf_BD2Wfl234K11qQOTOzLYOOJGMpEH8YEsZYPsj0f2aLJrQsc2WJukFccJIIdVilSHp0QpFat838L7A_cpP8I:1xh812:jdeVWZO-PmL_LMUq1ynfy5BUDbVQXKnD8W8tECr-zUc	2027-01-08 16:19:36.287829+00
qvkldqz4n0fko71gp00ep6ywajob8lft	.eJxVjDsOwjAQBe_iGlm7bNgklPScwXr-kQBypDipEHeHSCmgfTPzXsZhXQa31jS7MZqzYXP43TzCI5UNxDvKbbJhKss8erspdqfVXqeYnpfd_TsYUIdvTaGPLD4T0CoIDG6U0JPCZ08nlaTdUTMLCUOlbxogdSGItDlyNO8P4M831Q:1xfyqp:kiVNOiD7Ml8XghgTjI2nzQf-SzqJZXav4RZV0o1z9q0	2027-01-05 12:20:19.656215+00
h6oeascdp5lqp61euk28fc0rf2bx37zv	.eJxVj80OgjAQhN-lZ9NQstDVo3efodl2t4A_xdDixfjugiFGr_PNTGaeytFcejdnmdzA6qAMqN2v6ClcJK2Ez5S6UYcxlWnwerXojWZ9Glmux837V9BT7pc0tthwgz6wxxAqBIhCtQHjI7SB9hCtDcA1eS9okMDuOVZoAZpWDMtSSqEMD3GSCxX5rK2_4k1ypk7cnaaSti_m9QZDYks0:1xh9Rj:K8UKxsGMboAo9Aqt9Pr6OL1SDFd6pK3NW9e8HX5abDg	2027-01-08 17:51:15.845856+00
gdq2lde6n5j2d43htw4hn3qjuf00usiz	.eJxVj8sOwiAURP-FtSGlvF269xvIBS5tfdCmUDfGf7c1jdHtnJnJzJM4WGrvloKzGyI5EksOv5qHcMW8gXiB3I00jLnOg6ebhe600PMY8XbavX8FPZR-TYNJurU8MiYYZyboRrc-KI8hQUjaKG45MCEl58oyKTEJE4U0KjVcgRRrKYQ6PNBhqVDxM7b9incsBTp0E8w171eYeL0B5kpJtg:1xh6uQ:r20AV-nArxFtx1GGGfnOivmhsAtkr8SKfmyoZM-6bBQ	2027-01-08 15:08:42.11908+00
ik981wwzekfpyuv5hdwanamefwyjv08e	.eJxVjr0OwjAQg98lM4quvfQnjOw8Q3RJDC2gVmpSFsS7k6IOIG_2Z8sv5WTNg1sTFjdGdVSVOvx6XsId0xbEm0zXWYd5ysvo9YboPU36PEc8Tjv7NzBIGkq7JcOt79lEQl0FExvQBURkDMVevPfgos6SZUOBgaqxhQ_MFk3XllEJeXzCIWXJ-J6t3x-r8D7L:1xh9fE:Bk2HWWI57gdkGClh_klKWaw7Ea2KW9RISHVoXT0HQRM	2027-01-08 18:05:12.312199+00
52i9cxww68o0yn6jk0lzy6242xmjk6zy	.eJxVjssOgjAURP-la9O0tDRcl-79hua-ENRAYosb478LhoVu58yczMtkXOqQl6KPPIo5GjCH34yQbzptQK44XWbL81QfI9mtYnda7HkWvZ_27p9gwDKsa4YQ-14jx0CcvINWJUEiTB0LdiItRCAShy244BuJ3mHnQiL16oBXKXIdn5q1VKz6Pdu8P-pfP50:1xh9fV:ADF3UKP0tOoUWGPtW-oIQx2O3htxvjHqu-l1qBNSTvc	2027-01-08 18:05:29.423599+00
fdjkp5t6l2mv701k7mowroibmb0j63lw	.eJxVjsEOgjAQRP-lZ9NQstDFo3e_odnubgU1kNDCxfjvguGg13kzL_MygZbShyXrHAYxZ-PAnH7DSPzQcSdyp_E2WZ7GMg_R7hV70Gyvk-jzcnT_BD3lfltji400GFkiMlcIkJRqBy4maJk6SN4zSE0xKjok8J2kCj1A06oT3aTEZVg1aC5U9Pu2fn8AFctAEg:1xh9i0:0P6ZTOmRFeBSl2Tpfo53HI3cll2kFiW_UmxTIHKMbPE	2027-01-08 18:08:04.169132+00
\.


--
-- Name: auth_group_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.auth_group_id_seq', 1, false);


--
-- Name: auth_group_permissions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.auth_group_permissions_id_seq', 1, false);


--
-- Name: auth_permission_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.auth_permission_id_seq', 88, true);


--
-- Name: auth_user_groups_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.auth_user_groups_id_seq', 1, false);


--
-- Name: auth_user_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.auth_user_id_seq', 14, true);


--
-- Name: auth_user_user_permissions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.auth_user_user_permissions_id_seq', 1, false);


--
-- Name: complaints_communitycomment_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_communitycomment_id_seq', 18, true);


--
-- Name: complaints_communityissue_id_seq; Type: SEQUENCE SET; Schema: public; Owner: estatevoice_app
--

SELECT pg_catalog.setval('public.complaints_communityissue_id_seq', 34, true);


--
-- Name: complaints_communityissueupdate_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_communityissueupdate_id_seq', 19, true);


--
-- Name: complaints_communityreaction_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_communityreaction_id_seq', 14, true);


--
-- Name: complaints_communityreport_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_communityreport_id_seq', 15, true);


--
-- Name: complaints_complaint_id_seq; Type: SEQUENCE SET; Schema: public; Owner: estatevoice_app
--

SELECT pg_catalog.setval('public.complaints_complaint_id_seq', 26, true);


--
-- Name: complaints_complaintupdate_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_complaintupdate_id_seq', 9, true);


--
-- Name: complaints_directmessage_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_directmessage_id_seq', 38, true);


--
-- Name: complaints_estate_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_estate_id_seq', 2, true);


--
-- Name: complaints_estatemembership_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_estatemembership_id_seq', 15, true);


--
-- Name: complaints_notification_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_notification_id_seq', 229, true);


--
-- Name: complaints_passwordresetotp_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_passwordresetotp_id_seq', 6, true);


--
-- Name: complaints_registrationemailverification_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_registrationemailverification_id_seq', 7, true);


--
-- Name: complaints_residentconnection_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_residentconnection_id_seq', 10, true);


--
-- Name: complaints_residentprofile_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_residentprofile_id_seq', 14, true);


--
-- Name: complaints_securityratelimit_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.complaints_securityratelimit_id_seq', 42, true);


--
-- Name: django_admin_log_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.django_admin_log_id_seq', 31, true);


--
-- Name: django_content_type_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.django_content_type_id_seq', 22, true);


--
-- Name: django_migrations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: neondb_owner
--

SELECT pg_catalog.setval('public.django_migrations_id_seq', 40, true);


--
-- PostgreSQL database dump complete
--

\unrestrict RWaIhLBfKs1jztatZh8zyDUc1yhWNrUkjDWKcNoNkBkHnoc38d89bESDByPOwvf

