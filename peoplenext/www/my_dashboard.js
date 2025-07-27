$(document).ready(function () {
    renderData();
});

function renderData() {
    frappe.call({
        method: 'peoplenext.www.my_dashboard.get_dashboard_data',
        callback: function(response) {
            if (response.message) {
                const dashboardData = response.message;
                const actionTilesContainer = $('.action-tiles');
                actionTilesContainer.empty();    
                dashboardData.forEach(data => {
                    let tileHtml = '';
                    if (data.link) {
                        tileHtml += `<a href="${data.link}" style="text-decoration: none;">`;
                    }
                    tileHtml += `
                        <div class="action-tile ${data.class.toLowerCase()}">
                            <div class="tile-header">
                                <div class="tile-icon ${data.class.toLowerCase()}">
                                    <i class="${data.image}"></i>
                                </div>
                                <h3 class="tile-title">${data.title}</h3>
                            </div>
                            <div class="tile-count">${data.count}</div>
                            <p class="tile-description">${data.description}</p>
                        </div>
                    `;
                    if (data.link) {
                        tileHtml += '</a>';
                    }
                    actionTilesContainer.append(tileHtml);
                });
            }
        }
    });
}
document.addEventListener('DOMContentLoaded', function () {
    const hamburger = document.getElementById('hamburger');
    const sidebar = document.getElementById('sidebar');
    const closeSidebar = document.getElementById('closeSidebar');
    const overlay = document.getElementById('sidebarOverlay');

    hamburger.addEventListener('click', function () {
        sidebar.classList.add('active');
        overlay.classList.add('active');
    });

    closeSidebar.addEventListener('click', function () {
        sidebar.classList.remove('active');
        overlay.classList.remove('active');
    });

    overlay.addEventListener('click', function () {
        sidebar.classList.remove('active');
        overlay.classList.remove('active');
    });
});
