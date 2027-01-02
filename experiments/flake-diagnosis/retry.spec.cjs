const {test,expect}=require(process.env.PLAYWRIGHT_PATH+'/test');
test('stable',async()=>expect(1).toBe(1));
test('first-failure-then-pass',async({},info)=>expect(info.retry).toBeGreaterThan(0));
test('always-fail',async()=>expect(0).toBe(1));
test.skip('not-executed',async()=>{throw new Error('must not run')});
