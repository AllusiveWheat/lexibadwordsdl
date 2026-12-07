<script lang="ts">
	// let { data } = $props();
	// import {}
		import { page } from '$app/state';
		import InfiniteLoading, { type StateChanger } from 'svelte-infinite-loading';
	import { onMount } from 'svelte';
	import { untrack } from 'svelte';
	import { search } from '$lib/remote/data.remote'; 
	// let person = await(search({name:page.params.userid??= "",querycount:10,strict:true}))
	import type { PageData } from './$types';
		let { data }: { data: PageData } = $props();
		// let output = $derived(data.match_ids);
		let uid = $derived(data.uid)
		let skellyresults = $state({ match_ids: [] as number[], actualmatches: [] as Record<number,number>, loading: true,status: 570 });

	
		const initial = untrack(() => data);

		if (!initial.promise) {
			// console.log("woa here")
			Object.assign(skellyresults, initial.match_ids,initial.profile, { loading: false });
			// console.log(skellyresults)
			// console.log(initial)
		} else {
			// console.log("sob here")
			onMount(() => {
				Promise.resolve(initial.match_ids).then((result) => {
					Object.assign(skellyresults, result, { loading: false });
				}).catch(() => {
					Object.assign(skellyresults, { status: 500, loading: false });
				});
				Promise.resolve(initial.profile).then((result) => {
					Object.assign(skellyresults, result, { loading: false });
				}).catch(() => {
					Object.assign(skellyresults, { status: 500, loading: false });
				});
			});
		}
	console.log(skellyresults.status)
</script>

<div>

	I eat french bread {uid}
</div>




<svelte:head>
<meta property="og:title" content={`LexiSlurs${skellyresults.status}`} />
</svelte:head>



<!-- <svelte:head>
	<title>{statuscode === 200 ? personresults.currentusername : 'LexiSlurs'}</title>

	{#if statuscode === 200}
		<meta
			name="description"
			content={`${personresults.currentusername} has sent ${personresults.badwords || 'no'} bad word${!(personresults.badwords - 1) ? '' : 's'}`}
		/>
		<meta
			property="og:description"
			content={`${personresults.currentusername} has sent ${personresults.badwords || 'no'} bad word${!(personresults.badwords - 1) ? '' : 's'}`}
		/>
		<meta property="og:image" content={`/${personresults.steam64}/wordcloud`} />
		<meta
			name="twitter:description"
			content={`${personresults.currentusername} has sent ${personresults.badwords || 'no'} bad word${!(personresults.badwords - 1) ? '' : 's'}`}
		/>
		<meta name="twitter:image" content={`/${personresults.steam64}/wordcloud`} />
	{:else if statuscode === 404}
		<meta name="description" content="User not found" />
		<meta property="og:description" content="User not found" />
		<meta property="og:image" content={`${page.url.origin}/logo.png`} />
		<meta name="twitter:description" content="User not found" />
		<meta name="twitter:image" content={`${page.url.origin}/logo.png`} />
	{:else}
		<meta name="description" content="Error finding information" />
		<meta property="og:description" content="Error finding information" />
		<meta property="og:image" content={`${page.url.origin}/logo.png`} />
		<meta name="twitter:description" content="Error finding information" />
		<meta name="twitter:image" content={`${page.url.origin}/logo.png`} />
	{/if}

	<meta property="og:type" content="website" />
	<meta property="og:url" content={getsteamurl(page.url.href, false)} />
	<meta property="og:title" content="LexiSlurs" />


	<meta name="twitter:card" content="summary_large_image" />
	<meta name="twitter:title" content="LexiSlurs" />
</svelte:head> -->
