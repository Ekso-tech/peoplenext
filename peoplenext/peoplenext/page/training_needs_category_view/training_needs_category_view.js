frappe.pages['training-needs-category-view'].on_page_load = function(wrapper) {
	var page = frappe.ui.make_app_page({
		parent: wrapper,
		title: 'Training Needs by Category',
		single_column: true
	});

	// Add loading indicator
	var $loading = $('<div class="text-center" style="padding: 50px;"><i class="fa fa-spinner fa-spin fa-2x"></i><br><br>Loading Training Needs...</div>');
	page.main.append($loading);
	
	// Fetch the HTML content directly and render it
	$.ajax({
		url: '/training-needs-category-view',
		type: 'GET',
		success: function(html) {
			$loading.hide();
			
			// Create a container for the content with full width
			var $container = $('<div class="training-needs-category-view-content" style="width: 100%; margin: 0; padding: 0;"></div>');
			
			// Parse the HTML response
			var $temp = $('<div>').html(html);
			
			// Extract the workspace-page-layout or main content
			var $pageContent = $temp.find('.workspace-page-layout');
			
			if ($pageContent.length) {
				// Clone the content
				var clonedContent = $pageContent.clone();
				// Remove any conflicting styles/scripts from the clone
				clonedContent.find('style').each(function() {
					var styleContent = $(this).html();
					if (styleContent) {
						var styleId = 'training-needs-styles';
						if (!$('#' + styleId).length) {
							$('head').append('<style id="' + styleId + '">' + styleContent + '</style>');
						}
					}
					$(this).remove();
				});
				
			// Extract scripts before removing them
			var scripts = [];
			clonedContent.find('script').each(function() {
				var scriptContent = $(this).html();
				if (scriptContent) {
					scripts.push(scriptContent);
				}
				$(this).remove();
			});
			
			$container.html(clonedContent);
			} else {
				// Fallback: extract body content
				var $bodyContent = $temp.find('body');
				if ($bodyContent.length) {
					$container.html($bodyContent.html());
				} else {
					$container.html(html);
				}
			}
			
			// Make sure container uses full width
			$container.css({
				'width': '100%',
				'max-width': '100%',
				'margin': '0',
				'padding': '0'
			});
			
			page.main.css({
				'width': '100%',
				'max-width': '100%',
				'padding': '0'
			});
			
			page.main.append($container);
			
			// Execute scripts after DOM is updated
			setTimeout(function() {
				scripts.forEach(function(scriptContent) {
					try {
						eval(scriptContent);
					} catch(e) {
						console.warn('Error executing script:', e);
					}
				});
				
				// Initialize sidebar after scripts are executed
				setTimeout(function() {
					initSidebarForPage();
				}, 300);
			}, 100);
			
			// Sidebar initialization function
			function initSidebarForPage() {
				if (typeof frappe === 'undefined' || !frappe.call) {
					setTimeout(initSidebarForPage, 100);
					return;
				}
				
				frappe.call({
					method: 'frappe.desk.desktop.get_workspace_sidebar_items',
					callback: function(r) {
						if (r && r.message && r.message.pages) {
							const hasAccess = r.message.has_access || false;
							let pages = r.message.pages;
							
							pages = pages.filter(p => {
								const isPublic = p.public === 1 || p.public === true || p.public === '1' || p.public === 'True';
								if (!isPublic) {
									return p.for_user === frappe.session.user;
								}
								const isHidden = p.is_hidden === 1 || p.is_hidden === true || p.is_hidden === '1' || p.is_hidden === 'True';
								return !isHidden;
							});
							
							renderSidebarContent(pages, hasAccess);
						}
					}
				});
			}
			
			function renderSidebarContent(pages, hasAccess) {
				const $sidebar = $('#sidebar-content');
				if (!$sidebar.length) {
					setTimeout(function() { renderSidebarContent(pages, hasAccess); }, 100);
					return;
				}
				
				function createSlug(text) {
					if (!text) return '';
					if (typeof frappe !== 'undefined' && frappe.router && frappe.router.slug) {
						return frappe.router.slug(text);
					}
					return String(text).toLowerCase().replace(/ /g, '-').replace(/[^a-z0-9-]/g, '');
				}
				
				function escapeHtml(text) {
					if (!text) return '';
					const div = document.createElement('div');
					div.textContent = text;
					return div.innerHTML;
				}
				
				function getIconHtml(icon, isPrivate, indicatorColor) {
					if (isPrivate) {
						return `<span class="sidebar-item-icon"><span class="indicator ${indicatorColor || 'yellow'}"></span></span>`;
					}
					if (typeof frappe !== 'undefined' && frappe.utils && frappe.utils.icon) {
						return `<span class="sidebar-item-icon">${frappe.utils.icon(icon || 'folder-normal', 'md')}</span>`;
					}
					return `<span class="sidebar-item-icon"><i class="fa fa-folder"></i></span>`;
				}
				
				const validPages = (pages || []).filter(p => p && p.title);
				
				function isPageVisible(page) {
					const isHidden = page.is_hidden === 1 || page.is_hidden === true || page.is_hidden === '1' || page.is_hidden === 'True';
					return !isHidden;
				}
				
				const publicPages = validPages.filter(p => {
					const isPublic = p.public === 1 || p.public === true || p.public === '1' || p.public === 'True';
					if (!isPublic) return false;
					if (p.title === 'Welcome Workspace') return false;
					return isPageVisible(p);
				});
				
				const privatePages = validPages.filter(p => {
					if (p.public) return false;
					return p.for_user === frappe.session.user;
				});
				
				let html = '';
				
				if (publicPages.length > 0) {
					html += '<div class="standard-sidebar-label"><span>PUBLIC</span></div>';
					
					const rootPages = publicPages.filter(p => !p.parent_page || p.parent_page === '' || p.parent_page === null);
					const childPages = publicPages.filter(p => p.parent_page && p.parent_page !== '' && p.parent_page !== null);
					
					rootPages.forEach(function(page) {
						if (!page.title) return;
						const slug = createSlug(page.title);
						const currentPath = window.location.pathname || '';
						const isActive = currentPath.includes(slug);
						const pageTitle = escapeHtml(page.title);
						const iconHtml = getIconHtml(page.icon, false);
						
						const children = childPages.filter(child => 
							child.parent_page === page.title && isPageVisible(child)
						);
						
						html += `
							<div class="desk-sidebar-item standard-sidebar-item ${isActive ? 'selected' : ''}">
								<a href="/app/${slug}" class="item-anchor" title="${pageTitle}">
									${iconHtml}
									<span class="sidebar-item-label">${pageTitle}</span>
								</a>
							</div>
						`;
						
						if (children.length > 0) {
							children.forEach(function(child) {
								if (!child.title) return;
								const childSlug = createSlug(child.title);
								const childIsActive = currentPath.includes(childSlug);
								const childTitle = escapeHtml(child.title);
								const childIconHtml = getIconHtml(child.icon, false);
								
								html += `
									<div class="desk-sidebar-item standard-sidebar-item" style="padding-left: 20px;">
										<a href="/app/${childSlug}" class="item-anchor" title="${childTitle}">
											${childIconHtml}
											<span class="sidebar-item-label">${childTitle}</span>
										</a>
									</div>
								`;
							});
						}
					});
				}
				
				if (privatePages.length > 0) {
					html += '<div class="standard-sidebar-label" style="margin-top: 20px;"><span>PERSONAL</span></div>';
					privatePages.forEach(function(page) {
						if (!page.title) return;
						const slug = createSlug(page.title);
						const currentPath = window.location.pathname || '';
						const isActive = currentPath.includes(slug);
						const indicatorColor = page.indicator_color || 'yellow';
						const pageTitle = escapeHtml(page.title);
						const iconHtml = getIconHtml(page.icon, true, indicatorColor);
						
						html += `
							<div class="desk-sidebar-item standard-sidebar-item ${isActive ? 'selected' : ''}">
								<a href="/app/private/${slug}" class="item-anchor" title="${pageTitle}">
									${iconHtml}
									<span class="sidebar-item-label">${pageTitle}</span>
								</a>
							</div>
						`;
					});
				}
				
				$sidebar.html(html || '<div class="text-muted">No workspace pages available</div>');
			}
		},
		error: function(xhr, status, error) {
			$loading.html('<div class="alert alert-danger">Error loading page: ' + error + '</div>');
		}
	});
}

