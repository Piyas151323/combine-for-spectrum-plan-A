"""Run against a disposable local production preview. Only fresh browser profiles are used."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

CHAPTERS = ('trigonometry', 'inverse-trigonometry', 'differentiation', 'integration', 'straight-line')
FORM = '/tools/formetofy/'
LANGUAGES = {
    'bangugenic': ('hsc-bangla-flashcards-v1', 'grammar', 'terms'),
    'englishify': ('englishify-flashcards-v1', 'changing', 'prepositions'),
}


def check_routes(page, origin):
    parents = ['/', '/tools/']
    product_pages = [FORM + route for route in ('', 'index', 'progress', 'practice', 'formulas', 'creator')]
    product_pages += [FORM + kind + '/' + chapter for chapter in CHAPTERS for kind in ('practice', 'formulas')]
    for route in parents + product_pages + ['/tools/bangugenic/', '/tools/englishify/']:
        response = page.request.get(origin + route, headers={'Accept': 'text/html'})
        assert response.status == 200 and '<!doctype html>' in response.text().lower(), route
    for route in ['/missing.js', '/tools/unknown/', FORM + 'assets/missing.js', '/tools/englishify/missing.js']:
        assert page.request.get(origin + route).status == 404, route
    for route in product_pages:
        page.goto(origin + route)
        page.locator('main').wait_for()
        assert page.title() == 'Formetofy' and page.locator('main').inner_text().strip(), route


def check_responsive(page, origin):
    for width in (320, 390, 768, 1366):
        page.set_viewport_size({'width': width, 'height': 850})
        for route in ('/', '/tools/', FORM + 'formulas/trigonometry', '/tools/bangugenic/', '/tools/englishify/'):
            page.goto(origin + route)
            if route in ('/tools/bangugenic/', '/tools/englishify/'):
                page.wait_for_function("typeof storeReady !== 'undefined' && storeReady")
            else:
                page.locator('main').wait_for()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width, route)
    page.goto(origin)
    page.locator('.hero').wait_for()
    page.keyboard.press('Tab')
    assert page.locator(':focus').inner_text() == 'Skip to content'
    page.keyboard.press('Enter')
    assert page.locator(':focus').get_attribute('id') == 'main'


def check_test_exit(page, origin):
    page.goto(origin + FORM + 'practice')
    page.get_by_text('Trigonometry', exact=True).first.click()
    page.get_by_role('button', name=re.compile('Start Practice')).first.click()
    page.get_by_role('button', name='Skip', exact=True).wait_for()
    assert page.locator('nav').count() == 0
    page.go_back()
    page.wait_for_url('**/practice')
    page.locator('nav').wait_for()
    assert page.evaluate("localStorage.getItem('trig-attempts') === null")


def check_language_records(page, origin):
    for product, (key, chapter, other) in LANGUAGES.items():
        page.goto(origin + '/tools/' + product + '/')
        page.wait_for_function("typeof storeReady !== 'undefined' && storeReady")
        ids = page.evaluate('([a,b]) => [CHAPTERS[a].cards[0].id,CHAPTERS[b].cards[0].id]', [chapter, other])
        for name, card in zip((chapter, other), ids):
            page.evaluate("""([key,name,id])=>{
                const saved=JSON.parse(localStorage.getItem(key));
                saved.chapters[name]={updatedAt:100,cardStatusMap:{[id]:'review'},savedCardsMap:{[id]:true}};
                saved.ui.chapter=Object.keys(CHAPTERS)[0];
                localStorage.setItem(key,JSON.stringify(saved));
            }""", [key, name, card])
        page.reload()
        if product == 'englishify' and page.locator('#ob-dialog').is_visible():
            page.keyboard.press('Escape')
        page.wait_for_function("storeReady && Object.keys(savedCardsMap).length === 1")
        page.evaluate('resetProgressModal()')
        page.locator('button[onclick="closeResetModal()"]').click()
        assert page.evaluate('Object.keys(savedCardsMap).length') == 1
        page.evaluate('resetProgressModal()')
        page.locator('button[onclick="confirmResetProgress()"]').click()
        page.reload()
        page.wait_for_function('storeReady')
        assert page.evaluate("Object.keys(savedCardsMap).length === 0")
        assert page.evaluate("([key,ch,id])=>JSON.parse(localStorage.getItem(key)).chapters[ch].savedCardsMap[id]", [key, other, ids[1]])


def check_lessons(page, origin):
    for product in LANGUAGES:
        page.goto(origin + '/tools/' + product + '/')
        page.wait_for_function('storeReady')
        if product == 'englishify':
            page.locator('#ob-dialog').wait_for()
            for step in range(1, 9):
                assert str(step) in page.locator('#ob-counter').inner_text()
                page.locator('#ob-next').click()
            page.locator('#ob-dialog').wait_for(state='hidden')
        chapters = page.evaluate('Object.keys(CHAPTERS)')
        assert len(chapters) == (7 if product == 'bangugenic' else 6)
        for chapter in chapters:
            page.locator(f"""#chapter-bar-inner button[onclick="switchChapter('{chapter}')"]""").click()
            mode = 'quiz' if product == 'bangugenic' else 'flashcard'
            page.locator(f'#home-actions button[onclick*="{mode}"]').click()
            if page.evaluate("currentScreen === 'setup'"):
                page.locator('#setup-start').click()
            if mode == 'quiz':
                answer = page.evaluate('quizCorrectValue(quizCurrentCard)')
                options = page.locator('#quiz-options button')
                correct = next(btn for btn in options.all() if btn.locator('span').first.text_content() == answer)
                correct.click()
                assert page.evaluate("quizCorrectCount===1 && cardStatusMap[quizCurrentCard.id]==='mastered'")
            elif chapter == 'rearranging':
                sequence = page.evaluate('filteredDeck[currentIndex].sequences[0]')
                page.locator('[data-fk=cell-0]').click()
                for letter in sequence:
                    page.locator(f'[data-fk="pick-{letter}"]').click()
                page.locator('[data-fk=finish]').click()
                assert f'{len(sequence)} / {len(sequence)}' in page.locator('#passage-result').inner_text()
                page.locator('[data-fk=retry]').click()
                assert page.locator('[data-fk=finish]').is_disabled()
            elif chapter in ('modifiers', 'passageprep'):
                page.locator('[data-fk=revealall]').click()
                assert page.locator('[data-fk=revealall]').get_attribute('aria-pressed') == 'true'
                page.locator('[data-fk=keytoggle]').click()
                assert page.locator('#passage-answer-key li').count() > 0
            else:
                page.locator('#card-wrap').click()
                assert page.evaluate('isFlipped')
                page.locator('#btn-top-save').click()
                assert page.evaluate('Object.keys(savedCardsMap).length === 1')
            page.go_back()
            if page.evaluate("currentScreen === 'setup'"):
                page.go_back()
            page.wait_for_function("currentScreen === 'home'")


def check_history_recovery(page, origin):
    page.goto(origin + FORM + 'practice/differentiation')
    settings = dict(categories=['Elementary Derivatives'], chapterId='differentiation',
                    shuffle=False, reverseMode=False, questionCount=6)
    legacy = dict(id='legacy', date=10, score=1, total=1, accuracy=100,
                  timeTaken=2, settings=settings, mistakes=[], originalField='keep')
    raw = json.dumps([legacy, {'bad': True}], indent=2)
    totals = json.dumps(dict(totalTests=95, totalQuestions=100, correctAnswers=80, averageAccuracy=80))
    page.evaluate("""([raw, settings, totals])=>{
        localStorage.setItem('trig-attempts',raw);
        localStorage.setItem('trig-settings-differentiation',JSON.stringify(settings));
        localStorage.setItem('trig-stats',totals);
    }""", [raw, settings, totals])
    page.reload()
    page.get_by_role('button', name=re.compile('Start Practice')).first.click()
    for index in range(6):
        page.get_by_role('button', name='Skip', exact=True).click()
        if index < 5:
            page.get_by_role('button', name=re.compile('Next Question')).click()
    page.evaluate("""()=>{
        const set = Storage.prototype.setItem;
        Storage.prototype.setItem=function(key, value){
            if(key.startsWith('trig-attempts-recovery:')) throw new DOMException('Test quota', 'QuotaExceededError');
            set.call(this,key,value);
        };
        window.restoreWrites=()=>{Storage.prototype.setItem=set};
    }""")
    finish = page.get_by_role('button', name=re.compile('Finish Test'))
    finish.click()
    page.get_by_text('Could not save this attempt.', exact=False).first.wait_for()
    assert finish.is_visible()
    assert page.evaluate("localStorage.getItem('trig-attempts')") == raw
    assert page.evaluate("localStorage.getItem('trig-stats')") == totals
    page.evaluate('restoreWrites()')
    finish.click()
    page.wait_for_function("JSON.parse(localStorage.getItem('trig-stats')).totalTests===96")
    recovered = page.evaluate("JSON.parse(localStorage.getItem('trig-attempts'))")
    assert len(recovered) == 2 and recovered[1] == legacy and recovered[0]['total'] == 6
    page.goto(origin + FORM + 'progress')
    assert page.evaluate("Object.entries(localStorage).filter(([k])=>k.startsWith('trig-attempts-recovery:')).map(([,v])=>v)") == [raw]


def check_offline(page, origin):
    page.goto(origin + FORM)
    registration = page.evaluate("navigator.serviceWorker.ready.then(r=>r.scope)")
    assert registration == origin + FORM
    page.reload()
    page.wait_for_function('!!navigator.serviceWorker.controller')
    manifest = page.locator('link[rel=manifest]')
    assert manifest.count() == 1
    data = page.request.get(manifest.evaluate('(el)=>el.href')).json()
    assert data['start_url'] == data['scope'] == FORM
    for icon in data['icons']:
        assert page.request.get(origin + icon['src']).status == 200
    page.unroute_all(behavior='wait')
    page.context.set_offline(True)
    try:
        page.goto(origin + FORM + 'formulas/differentiation')
        page.locator('main').wait_for()
        assert page.title() == 'Formetofy'
    finally:
        page.context.set_offline(False)
    for route in ('/', '/tools/', '/tools/bangugenic/', '/tools/englishify/'):
        page.goto(origin + route, wait_until='commit')
        assert page.evaluate('navigator.serviceWorker.controller === null')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('origin')
    parser.add_argument('--engine', choices=['chromium', 'firefox', 'webkit'], default='chromium')
    parser.add_argument('--executable')
    parser.add_argument('--tailwind', type=Path, help='Optional local copy of the original Tailwind CDN script')
    args = parser.parse_args()
    origin = args.origin.rstrip('/')
    assert urlsplit(origin).hostname in ('localhost','127.0.0.1','::1'), 'Use a local test server.'
    with sync_playwright() as playwright:
        browser = getattr(playwright, args.engine).launch(executable_path=args.executable)
        print(args.engine, browser.version, flush=True)
        for check in (check_routes, check_responsive, check_test_exit, check_language_records, check_lessons, check_history_recovery, check_offline):
            ctx = browser.new_context(reduced_motion='reduce')
            page = ctx.new_page()
            page.set_default_timeout(8000)
            if args.tailwind:
                def external(route):
                    if urlsplit(route.request.url).hostname == 'cdn.tailwindcss.com':
                        route.fulfill(path=args.tailwind, content_type='application/javascript')
                    else:
                        route.abort()
                page.route('https://**/*', external)
            check(page, origin)
            ctx.close()
            print('PASS', check.__name__, flush=True)
        browser.close()


if __name__ == '__main__':
    main()
